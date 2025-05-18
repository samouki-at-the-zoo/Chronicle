from match import MatchConfig, process_classifications
from article_classification import ClassificationConfig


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

    process_classifications(texas__match_config)
    process_classifications(arizona__match_config)
