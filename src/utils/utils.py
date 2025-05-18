import random
import time
import os
import argparse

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


def next_step(message="continue?"):
    action = input(f"\{message} y/n\t").strip()
    print()
    while action not in ["y", "n"]:
        print("Invalid choice: ")
        action = input("continue? y/n\t")
        print()

    return action == "y"


def parse_args():
    parser = argparse.ArgumentParser(description="Process newspaper articles")
    parser.add_argument(
        "--continue",
        dest="continue_processing",
        action="store_true",
        help="Continue processing without confirmation",
    )
    return parser.parse_args()


def data_exists():
    newspapers = ["texas", "arizona", "sandiego"]
    for newspaper in newspapers:
        processed_path = f"./out/{newspaper}/processed_articles.txt"
        if os.path.exists(processed_path):
            with open(processed_path, "r") as f:
                if f.read().strip():
                    return True
    return False
