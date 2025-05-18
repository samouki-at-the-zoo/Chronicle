from utils.utils import data_exists, next_step, parse_args

from classification.match import MatchConfig, export_classification_results
from classification.article_classification import (
    ClassificationConfig,
    classify_in_batches,
)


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

    # Export classification results
    print("Starting article classification export")

    print(f"Exporting {texas__match_config.NEWSPAPER} articles")
    export_classification_results(texas__match_config)

    print(f"Exporting {arizona__match_config.NEWSPAPER} articles")
    export_classification_results(arizona__match_config)

    print(f"Exporting {sandiego__match_config.NEWSPAPER} articles")
    export_classification_results(sandiego__match_config)

    print("Finished article classification export")
    print("ok")
