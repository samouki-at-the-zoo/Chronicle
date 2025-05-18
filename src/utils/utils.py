import random
import time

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
