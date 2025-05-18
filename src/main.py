import os
import json
import time
import tiktoken
from utils import next_step
from dotenv import load_dotenv
from prompt import short_system_prompt
import openai
from openai import OpenAI
from output_errors import OpenaiError as E

load_dotenv()

client = OpenAI(api_key=os.getenv("OPEN_AI_KEY"))
MODEL = "gpt-4"
MAX_CONTEXT_LENGTH = 8192
MAX_COMPLETION_TOKENS = 1000
MAX_INPUT_TOKENS = MAX_CONTEXT_LENGTH - MAX_COMPLETION_TOKENS
WAIT_TIME = 0.8


def num_tokens_from_messages(messages, model=MODEL) -> int:
    """Return the number of tokens used by a list of messages."""
    try:
        encoding = tiktoken.encoding_for_model(model)
    except KeyError:
        encoding = tiktoken.get_encoding("cl100k_base")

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


def process_articles_in_batches(file_path, system_prompt, token_buffer=200):
    """
    Process articles in dynamically sized batches based on token limits.

    Args:
        file_path: Path to the JSON file containing articles
        system_prompt: The system prompt to use for classification
        token_buffer: Buffer tokens to avoid hitting the exact limit
    """

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": "[]"},
    ]

    base_tokens = num_tokens_from_messages(messages)

    available_tokens = MAX_INPUT_TOKENS - base_tokens - token_buffer

    print(f"System prompt and message overhead uses approximately {base_tokens} tokens")
    print(f"Available tokens for article content: {available_tokens}")
    print(f"Total context limit: {MAX_CONTEXT_LENGTH} tokens")
    print(f"Reserved for completion: {MAX_COMPLETION_TOKENS} tokens")

    print(f"Loading articles from {file_path}...")
    with open(file_path, "r") as f:
        all_articles = json.load(f)

    total_articles = len(all_articles)
    print(f"Loaded {total_articles} articles")

    processed_count = 0
    current_batch = []
    current_batch_tokens = 0

    for article in all_articles:
        article_json = json.dumps(article)
        article_tokens = num_tokens_from_string(article_json)

        # if this would be the first article in the batch but it's already too large
        if not current_batch and article_tokens > available_tokens:
            print(
                f"Warning: Article {article.get('ID', 'unknown')} is too large ({article_tokens} tokens) to fit in a single batch."
            )
            print("Skipping this article. Consider truncating its content.")
            continue

        if current_batch and (
            current_batch_tokens + article_tokens + 10 > available_tokens
        ):

            batch_json = json.dumps(current_batch)
            final_message_tokens = num_tokens_from_messages(
                [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": batch_json},
                ]
            )

            print(
                f"Processing batch of {len(current_batch)} articles (est. {final_message_tokens} input tokens)"
            )

            result = pipeline(current_batch, MAX_COMPLETION_TOKENS)

            processed_count += len(current_batch)
            print(
                f"Progress: {processed_count}/{total_articles} articles processed ({processed_count/total_articles*100:.2f}%)"
            )

            if not next_step():
                print("Processing stopped by user")
                break

            current_batch = []
            current_batch_tokens = 0

        current_batch.append(article)
        current_batch_tokens += article_tokens + 10

    if current_batch:
        batch_json = json.dumps(current_batch)
        final_message_tokens = num_tokens_from_messages(
            [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": batch_json},
            ]
        )

        print(
            f"Processing final batch of {len(current_batch)} articles (est. {final_message_tokens} input tokens)"
        )
        result = pipeline(current_batch, MAX_COMPLETION_TOKENS)

        processed_count += len(current_batch)
        print(
            f"Progress: {processed_count}/{total_articles} articles processed ({processed_count/total_articles*100:.2f}%)"
        )

    print(
        f"Processing complete. {processed_count}/{total_articles} articles processed."
    )


def analyze_message(text, instruction, model="gpt-4", temperature=0.2, max_tokens=1000):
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
                        "content": instruction,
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

            if tries < 10:
                E.api_error_retry(e)
                failed = True
                tries += 1
                time.sleep(10)
            else:
                E.api_error_too_many_exceptions(e)
                raise e

        except openai.ServiceUnavailableError as e:
            E.service_unavailable(e)

            if tries < 10:
                E.service_unavailable_retry(e)
                failed = True
                tries += 1
                time.sleep(10)
            else:
                E.service_unavailable_too_many_exceptions(e)
                raise e

        except openai.APIConnectionError as e:
            E.failed_to_connect(e)
            pass
        except openai.RateLimitError as e:
            E.exceeded_rate_limit(e)
            pass

        # If the text is too long, we truncate it and try again
        except openai.InvalidRequestError as e:
            E.invalid_request(e)

            # If it's a token limit error, print additional information
            if "maximum context length" in str(e):
                print(
                    f"Token limit exceeded. Consider reducing batch size or shortening system prompt."
                )

            time.sleep(5)
            words = text.split()
            num_words_to_remove = round(len(words) * 0.1)
            remaining_words = words[:-num_words_to_remove]
            text = " ".join(remaining_words)
            failed = True

        except Exception as e:
            print(f"Caught unhandled error: {e}")
            failed = True
            tries += 1
            if tries >= 10:
                raise e
            time.sleep(10)

    result = ""
    for choice in response.choices:
        result += choice.message.content

    return result


def pipeline(articles, system_prompt, max_completion_tokens=1000):
    """Process a batch of articles through the classification pipeline."""
    batch_size = len(articles)
    print(f"Sending batch of {batch_size} articles to GPT-4...")

    # Convert the articles to JSON and send to GPT-4
    res = analyze_message(
        json.dumps(articles), system_prompt, MODEL, 0.2, max_completion_tokens
    )

    # Save the classifications to a file
    timestamp = time.strftime("%Y%m%d-%H%M%S")
    output_dir = "./out/texas"
    os.makedirs(output_dir, exist_ok=True)
    output_file = f"{output_dir}/classifications_batch_{batch_size}_{timestamp}.json"

    try:
        with open(output_file, "w") as f:
            f.write(res)
        print(f"Saved classifications to {output_file}")
    except Exception as e:
        print(f"Error saving classifications: {e}")
        print("Classification results:")
        print(res)

    # Add a delay to avoid rate limiting
    wait_time = WAIT_TIME * 10
    print(f"Waiting {wait_time} seconds before next batch...")
    time.sleep(wait_time)

    return res


if __name__ == "__main__":

    process_articles_in_batches("./out/texas/article_content.json", short_system_prompt)
