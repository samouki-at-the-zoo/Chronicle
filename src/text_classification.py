import os
import time
import json
from dotenv import load_dotenv
import openai
from openai import OpenAI
from output_errors import OpenaiError as E


load_dotenv()


MODEL = "gpt-4"
MAX_CONTEXT_LENGTH = 8192
MAX_COMPLETION_TOKENS = 1000
MAX_INPUT_TOKENS = MAX_CONTEXT_LENGTH - MAX_COMPLETION_TOKENS


def analyze_message(
    text, instruction=system_prompt, model="gpt-4", temperature=0.2, max_tokens=1000
):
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
            # Use the provided max_tokens parameter
            response = client.chat.completions.create(
                model=model,
                temperature=temperature,
                max_tokens=max_tokens,  # Using the parameter value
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
            # Log the error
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


def pipeline(articles, max_completion_tokens=1000):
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
