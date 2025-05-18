from article_classification import ClassificationConfig, process_articles_in_batches
from match import MatchConfig, process_classifications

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
    process_articles_in_batches(texas__classification_config)
    process_articles_in_batches(arizona__classification_config)
    process_articles_in_batches(sandiego__classification_config)

    process_classifications(texas__classification_config)
    process_classifications(arizona__classification_config)
    process_classifications(sandiego__match_config)

    print("ok")
