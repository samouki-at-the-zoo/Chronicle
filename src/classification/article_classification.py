import os
import json
import time
from dotenv import load_dotenv
import openai
from openai import OpenAI
import tiktoken
from utils.utils import next_step, OK, ERROR
from classification.prompt import SYSTEM_PROMPT
from classification.output_errors import OpenaiError as E

load_dotenv()


client = OpenAI(api_key=os.getenv("OPEN_AI_KEY"))


class ClassificationConfig:
    def __init__(
        self, data_file, output_dir, processed_articles_file, failed_articles_file
    ):
        self.DATA_FILE = data_file
        self.OUTPUT_DIR = output_dir
        self.PROCESSED_ARTICLES_FILE = processed_articles_file
        self.FAILED_ARTICLES_FILE = failed_articles_file

    def __str__(self):
        return f"ClassificationConfig(data_file={self.DATA_FILE}, output_dir={self.OUTPUT_DIR}, processed_articles_file={self.PROCESSED_ARTICLES_FILE}, failed_articles_file={self.FAILED_ARTICLES_FILE})"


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


def get_processed_article_ids(config):
    """Read the processed articles file and return a set of processed IDs."""
    if not os.path.exists(config.PROCESSED_ARTICLES_FILE):
        return set()

    with open(config.PROCESSED_ARTICLES_FILE, "r") as f:
        return set(int(line.strip()) for line in f if line.strip().isdigit())


def log_processed_articles(config, article_ids):
    """Log processed article IDs to a file."""
    os.makedirs(os.path.dirname(config.PROCESSED_ARTICLES_FILE), exist_ok=True)

    processed_ids = get_processed_article_ids(config)
    processed_ids.update(article_ids)

    with open(config.PROCESSED_ARTICLES_FILE, "w") as f:
        for article_id in sorted(processed_ids):
            f.write(f"{article_id}\n")


def log_failed_article(config, article_id):
    """Log a failed article ID to a file."""
    os.makedirs(os.path.dirname(config.FAILED_ARTICLES_FILE), exist_ok=True)

    with open(config.FAILED_ARTICLES_FILE, "a") as f:
        f.write(f"{article_id}\n")


def filter_article_fields(article):
    """Keep only the necessary fields for classification."""
    return {
        "ID": article["ID"],
        "Headline": article["Headline"],
        "Content": article["Content"],
    }


def classify_in_batches(
    config, token_buffer=200, resume=True, interactive=False, max_articles=None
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

    print(f"\nLoading articles from {config.DATA_FILE}...")
    with open(config.DATA_FILE, "r") as f:
        all_articles = json.load(f)

    processed_ids = get_processed_article_ids(config) if resume else set()
    if processed_ids:
        print(f"Skipping {len(processed_ids)} already processed articles")

    articles_to_process = [a for a in all_articles if a["ID"] not in processed_ids]
    if max_articles:
        articles_to_process = articles_to_process[:max_articles]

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
            log_failed_article(config, article["ID"])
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
                log_processed_articles(config, batch_ids)
                pipeline(config, current_batch, MAX_COMPLETION_TOKENS)

            except Exception as e:
                print(f"Error processing batch: {e}")
                for article_id in batch_ids:
                    log_failed_article(config, article_id)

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
            log_processed_articles(config, batch_ids)
            pipeline(config, current_batch, MAX_COMPLETION_TOKENS)

        except Exception as e:
            print(f"Error processing batch: {e}")

            for article_id in batch_ids:
                log_failed_article(config, article_id)

        processed_count += len(current_batch)
        print(
            f"Progress: {processed_count}/{total_articles} articles processed ({processed_count/total_articles*100:.2f}%)"
        )

    print(
        f"\nProcessing complete. {processed_count}/{total_articles} articles processed."
    )

    with open(config.FAILED_ARTICLES_FILE, "r") as f:
        failed_ids = [line.strip() for line in f if line.strip()]
    if failed_ids:
        print(
            f"Note: {len(failed_ids)} articles failed processing. See {config.FAILED_ARTICLES_FILE}"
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
            return (ERROR, None)

        except openai.APIConnectionError as e:
            E.failed_to_connect(e)
            return (ERROR, None)

        except openai.RateLimitError as e:
            E.exceeded_rate_limit(e)
            return (ERROR, None)

        # If the text is too long, we truncate it and try again
        except openai.InvalidRequestError as e:
            E.invalid_request(e)

            # If it's a token limit error, print additional information
            if "maximum context length" in str(e):
                print(
                    f"Token limit exceeded. Consider reducing batch size or shortening system prompt."
                )
            return (ERROR, None)

        except Exception as e:
            print(f"Caught unhandled error: {e}")
            return (ERROR, None)

    result = ""
    for choice in response.choices:
        result += choice.message.content

    return (OK, result)


def pipeline(config, articles, max_completion_tokens=1000):
    """Process a batch of articles through the classification pipeline."""
    batch_size = len(articles)
    print(f"Sending batch of {batch_size} articles to GPT-4...")

    (status, data) = analyze_message(
        json.dumps(articles), MODEL, 0.2, max_completion_tokens
    )

    if status == ERROR:
        return

    timestamp = time.strftime("%Y%m%d-%H%M%S")
    output_file = f"{config.OUTPUT_DIR}/batch_{timestamp}.json"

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
