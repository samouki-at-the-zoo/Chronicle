import time
import random
import texas_article_processing


ERROR = "error"
OK = "ok"


def sleep_for_a_bit():
    delay = 1 + random.random() * 4
    print(f"Waiting {delay:.2f} seconds before request...")
    time.sleep(delay)


def write_to_file(output_filename: str, response_text: str):
    with open(output_filename, "w", encoding="utf-8") as file:
        file.write(response_text)
    print(f"Successfully saved HTML to {output_filename}")


if __name__ == "__main__":
    texas_article_processing.main()
