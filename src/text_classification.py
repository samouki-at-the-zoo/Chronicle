import os
import time
import openai
from openai import OpenAI
import pandas as pd
import numpy as np
import json
from output_errors import OpenaiError as E
from prompt import system_prompt

MODEL = "gpt-4"
MAX_TOKENS = 8000
WAIT_TIME = 0.8

client = OpenAI(api_key=os.environ["OPEN_AI_KEY"])


def analyze_message(text, instruction, model="gpt-4", temperature=0.2):
    print(f"Analyzing message...")

    response = None
    tries = 0
    failed = True

    while failed:
        try:
            client.chat.completions.create(
                model=model,
                temperature=temperature,
                messages=[
                    {
                        "role": "system",
                        "content": f"'{instruction}'",
                    },  # The system instruction tells the bot how it is supposed to behave
                    {
                        "role": "user",
                        "content": f"'{text}'",
                    },  # This provides the text to be analyzed.
                ],
            )
            failed = False

        # Handle errors.
        # If the API gets an error, perhaps because it is overwhelmed, we wait 10 seconds and then we try again.
        # We do this 10 times, and then we give up.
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

        # If the text is too long, we truncate it and try again. Note that if you get this error, you probably want to chunk your texts.
        except openai.InvalidRequestError as e:
            # Shorten request text
            E.invalid_request(e)
            time.sleep(5)
            words = text.split()
            num_words_to_remove = round(len(words) * 0.1)
            remaining_words = words[:-num_words_to_remove]
            text = " ".join(remaining_words)
            failed = True

        except Exception as e:
            print(f"Caught unhandled error.")
            pass

    result = ""
    for choice in response.choices:
        result += choice.message.content

    return result


def pipeline(chunk_size=10, round=1):
    # we have a bunch of articles
    # we want to chunk them up for classification
    start = 10 * (round - 1)
    end = start + chunk_size

    with open("./out/arizona/article_content.json", "r", encoding="utf-8") as f:
        data = json.load()

        for idx in range(0, len(data), chunk_size):
            yield data[idx : idx + chunk_size]

    # we will take 10 articles from a list
    # and send those over to chatGPT
    # we will get a response of up to 10 article classifications
    # we will write those out to a CSV

    # continue on to the next chunk
    ...
