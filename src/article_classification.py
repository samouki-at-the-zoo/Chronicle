import os
import json
import time
import tiktoken
from main import FAILED_ARTICLES_FILE, OUTPUT_DIR, PROCESSED_ARTICLES_FILE
from utils import next_step, OK, ERROR
from dotenv import load_dotenv
from prompt import SYSTEM_PROMPT
import openai
from openai import OpenAI
from output_errors import OpenaiError as E

load_dotenv()

client = OpenAI(api_key=os.getenv("OPEN_AI_KEY"))


class Config:
    def __init__(self, model, max_context_length, max_completion_tokens):
        self.model = model
        self.max_context_length = max_context_length
        self.max_completion_tokens = max_completion_tokens
        self.max_input_tokens = max_context_length - max_completion_tokens
        self.wait_time = 5
        self.token_buffer = 200
        self.resume = True
        self.interactive = False

    def __str__(self):
        """String representation showing all config values"""
        return (
            f"Config(model={self.model}, max_context_length={self.max_context_length}, "
            f"max_completion_tokens={self.max_completion_tokens}, "
            f"max_input_tokens={self.max_input_tokens}, wait_time={self.wait_time})"
        )


config = Config(
    model="gpt-4",
    max_context_length=8192,
    max_completion_tokens=1000,
)

MODEL = "gpt-4"
MAX_CONTEXT_LENGTH = 8192
MAX_COMPLETION_TOKENS = 1000
MAX_INPUT_TOKENS = MAX_CONTEXT_LENGTH - MAX_COMPLETION_TOKENS
WAIT_TIME = 5


def num_tokens_from_messages(messages, model=MODEL) -> int:
    """Return the number of tokens used by a list of messages."""
    encoding = tiktoken.encoding_for_model(model)

    tokens_per_message = 3
    tokens_per_name = 1

    num_tokens = 0
    for message in messages:
        num_tokens += tokens_per_message
        for key, value in message.items():
            num_tokens += len(encoding.encode(value))
            if key == "name":
                num_tokens += tokens_per_name
    num_tokens += 3
    return num_tokens


def num_tokens_from_string(string: str, model=MODEL) -> int:
    """Returns the number of tokens in a text string."""
    encoding = tiktoken.encoding_for_model(model)
    num_tokens = len(encoding.encode(string))
    return num_tokens


def get_processed_article_ids():
    """Read the processed articles file and return a set of processed IDs."""
    if not os.path.exists(PROCESSED_ARTICLES_FILE):
        return set()

    with open(PROCESSED_ARTICLES_FILE, "r") as f:
        return set(int(line.strip()) for line in f if line.strip().isdigit())


def log_processed_articles(article_ids):
    """Log processed article IDs to a file."""
    os.makedirs(os.path.dirname(PROCESSED_ARTICLES_FILE), exist_ok=True)

    processed_ids = get_processed_article_ids()
    processed_ids.update(article_ids)

    with open(PROCESSED_ARTICLES_FILE, "w") as f:
        for article_id in sorted(processed_ids):
            f.write(f"{article_id}\n")


def log_failed_article(article_id):
    """Log a failed article ID to a file."""
    os.makedirs(os.path.dirname(FAILED_ARTICLES_FILE), exist_ok=True)

    with open(FAILED_ARTICLES_FILE, "a") as f:
        f.write(f"{article_id}\n")


def filter_article_fields(article):
    """Keep only the necessary fields for classification."""
    return {
        "ID": article["ID"],
        "Headline": article["Headline"],
        "Content": article["Content"],
    }


def process_articles_in_batches(
    file_path, token_buffer=200, resume=True, interactive=False
):
    """
    Process articles in dynamically sized batches based on token limits.

    Args:
        file_path: Path to the JSON file containing articles
        system_prompt: The system prompt to use for classification
        token_buffer: Buffer tokens to avoid hitting the exact limit
        resume: If True, skip already processed articles
    """
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": "[]"},
    ]

    base_tokens = num_tokens_from_messages(messages)
    available_tokens = MAX_INPUT_TOKENS - base_tokens - token_buffer

    print(f"System prompt and message overhead uses approximately {base_tokens} tokens")
    print(f"Available tokens for article content: {available_tokens}")
    print(f"Total context limit: {MAX_CONTEXT_LENGTH} tokens")
    print(f"Reserved for completion: {MAX_COMPLETION_TOKENS} tokens")

    print(f"\nLoading articles from {file_path}...")
    with open(file_path, "r") as f:
        all_articles = json.load(f)

    processed_ids = get_processed_article_ids() if resume else set()
    if processed_ids:
        print(f"Skipping {len(processed_ids)} already processed articles")

    articles_to_process = [a for a in all_articles if a["ID"] not in processed_ids]
    total_articles = len(articles_to_process)
    print(f"Processing {total_articles} articles\n")

    processed_count = 0
    current_batch = []
    current_batch_tokens = 0

    for article in articles_to_process:

        filtered_article = filter_article_fields(article)
        article_json = json.dumps(filtered_article)
        article_tokens = num_tokens_from_string(article_json)

        # If this would be the first article in the batch but it's already too large
        if not current_batch and article_tokens > available_tokens:
            print(
                f"\nWarning: Article {article.get('ID', 'unknown')} is too large ({article_tokens} tokens) to fit in a single batch."
            )
            print("Logging as failed and skipping this article.")
            log_failed_article(article["ID"])
            continue

        # If adding this article would exceed our token limit, process the current batch
        if current_batch and (
            current_batch_tokens + article_tokens + 10 > available_tokens
        ):

            batch_json = json.dumps(current_batch)
            final_message_tokens = num_tokens_from_messages(
                [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": batch_json},
                ]
            )

            print(
                f"\nProcessing batch of {len(current_batch)} articles (est. {final_message_tokens+1000} input tokens)"
            )

            batch_ids = [a["ID"] for a in current_batch]

            try:
                log_processed_articles(batch_ids)
                pipeline(current_batch, MAX_COMPLETION_TOKENS)

            except Exception as e:
                print(f"Error processing batch: {e}")
                for article_id in batch_ids:
                    log_failed_article(article_id)

            processed_count += len(current_batch)
            print(
                f"Progress: {processed_count}/{total_articles} articles processed ({processed_count/total_articles*100:.2f}%)"
            )

            if interactive and not next_step():
                print("Processing stopped by user")
                break

            current_batch = []
            current_batch_tokens = 0

        current_batch.append(filtered_article)
        current_batch_tokens += article_tokens + 10

    if current_batch:
        batch_json = json.dumps(current_batch)
        final_message_tokens = num_tokens_from_messages(
            [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": batch_json},
            ]
        )

        print(
            f"\nProcessing final batch of {len(current_batch)} articles (est. {final_message_tokens} input tokens)"
        )

        batch_ids = [a["ID"] for a in current_batch]

        try:
            log_processed_articles(batch_ids)
            pipeline(current_batch, MAX_COMPLETION_TOKENS)

        except Exception as e:
            print(f"Error processing batch: {e}")

            for article_id in batch_ids:
                log_failed_article(article_id)

        processed_count += len(current_batch)
        print(
            f"Progress: {processed_count}/{total_articles} articles processed ({processed_count/total_articles*100:.2f}%)"
        )

    print(
        f"\nProcessing complete. {processed_count}/{total_articles} articles processed."
    )

    with open(FAILED_ARTICLES_FILE, "r") as f:
        failed_ids = [line.strip() for line in f if line.strip()]
    if failed_ids:
        print(
            f"Note: {len(failed_ids)} articles failed processing. See {FAILED_ARTICLES_FILE}"
        )


def analyze_message(text, model="gpt-4", temperature=0.2, max_tokens=1000):
    """
    Send text to OpenAI's API for analysis using the specified model and system instruction.

    Args:
        text: The text content to analyze (in this case, JSON-formatted articles)
        instruction: The system prompt that defines the task
        model: The OpenAI model to use (default: gpt-4)
        temperature: Controls randomness (lower = more deterministic)
        max_tokens: Maximum tokens in the completion (default: 1000)

    Returns:
        The model's response text
    """
    print(f"Analyzing message...")

    response = None
    tries = 0
    failed = True

    while failed:
        try:
            response = client.chat.completions.create(
                model=model,
                temperature=temperature,
                max_tokens=max_tokens,
                messages=[
                    {
                        "role": "system",
                        "content": SYSTEM_PROMPT,
                    },
                    {
                        "role": "user",
                        "content": text,
                    },
                ],
            )
            failed = False

        # Handle errors
        except openai.APIError as e:
            E.api_error(e)
            return (ERROR, [])

        except openai.APIConnectionError as e:
            E.failed_to_connect(e)
            return (ERROR, [])

        except openai.RateLimitError as e:
            E.exceeded_rate_limit(e)
            return (ERROR, [])

        # If the text is too long, we truncate it and try again
        except openai.InvalidRequestError as e:
            E.invalid_request(e)

            # If it's a token limit error, print additional information
            if "maximum context length" in str(e):
                print(
                    f"Token limit exceeded. Consider reducing batch size or shortening system prompt."
                )
            return (ERROR, [])

        except Exception as e:
            print(f"Caught unhandled error: {e}")
            return (ERROR, [])

    result = ""
    for choice in response.choices:
        result += choice.message.content

    return (OK, result)


def pipeline(articles, max_completion_tokens=1000):
    """Process a batch of articles through the classification pipeline."""
    batch_size = len(articles)
    print(f"Sending batch of {batch_size} articles to GPT-4...")

    (status, data) = analyze_message(
        json.dumps(articles), MODEL, 0.2, max_completion_tokens
    )

    if status == ERROR:
        return

    timestamp = time.strftime("%Y%m%d-%H%M%S")
    output_file = f"{OUTPUT_DIR}/batch_{timestamp}.json"

    try:
        with open(output_file, "w") as f:
            f.write(data)
        print(f"Saved classifications to {output_file}")

    except Exception as e:
        print(f"Error saving classifications: {e}")
        print("Classification results:")
        print(data)

    wait_time = WAIT_TIME
    print(f"Waiting {wait_time} seconds before next batch...")
    time.sleep(wait_time)

    return data
