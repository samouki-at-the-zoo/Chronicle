import argparse
import os
from utils.utils import next_step

from classification.match import MatchConfig, export_classification_results
from classification.article_classification import (
    ClassificationConfig,
    classify_in_batches,
)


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


texas__classification_config = ClassificationConfig(
    data_file="./out/texas/article_content.json",
    output_dir="./out/texas/classifications",
    processed_articles_file="./out/texas/processed_articles.txt",
    failed_articles_file="./out/texas/failed_articles.txt",
)

arizona__classification_config = ClassificationConfig(
    data_file="./out/arizona/article_content.json",
    output_dir="./out/arizona/classifications",
    processed_articles_file="./out/arizona/processed_articles.txt",
    failed_articles_file="./out/arizona/failed_articles.txt",
)


sandiego__classification_config = ClassificationConfig(
    data_file="./out/sandiego/article_content.json",
    output_dir="./out/sandiego/classifications",
    processed_articles_file="./out/sandiego/processed_articles.txt",
    failed_articles_file="./out/sandiego/failed_articles.txt",
)


texas__match_config = MatchConfig(
    data_file="./out/texas/article_content.json",
    output_dir="./out/texas/classifications",
    newspaper="The Texas Tribune",
)


arizona__match_config = MatchConfig(
    data_file="./out/arizona/article_content.json",
    output_dir="./out/arizona/classifications",
    newspaper="Arizona Daily",
)

sandiego__match_config = MatchConfig(
    data_file="./out/sandiego/article_content.json",
    output_dir="./out/sandiego/classifications",
    newspaper="The San Diego Union-Tribune",
)

if __name__ == "__main__":
    args = parse_args()

    should_continue = True
    if data_exists() and not args.continue_processing:
        print("Existing processed data found.")
        should_continue = next_step("Do you want to continue from where we left off?")

    if not should_continue:
        print("Operation cancelled by user.")
        exit(0)

    # Process articles in batches
    print("Starting article classification")

    print(f"Processing {texas__classification_config.NEWSPAPER} articles")
    classify_in_batches(texas__classification_config)

    print(f"Processing {arizona__classification_config.NEWSPAPER} articles")
    classify_in_batches(arizona__classification_config)

    print(f"Processing {sandiego__classification_config.NEWSPAPER} articles")
    classify_in_batches(sandiego__classification_config)

    print("Finished article classification")

    # After processing articles, we now process classifications
    print("Starting classification processing")

    print(f"Processing {texas__match_config.NEWSPAPER} classifications")
    export_classification_results(texas__match_config)

    print(f"Processing {arizona__match_config.NEWSPAPER} classifications")
    export_classification_results(arizona__match_config)

    print(f"Processing {sandiego__match_config.NEWSPAPER} classifications")
    export_classification_results(sandiego__match_config)

    print("Finished classification processing")

    print("ok")
