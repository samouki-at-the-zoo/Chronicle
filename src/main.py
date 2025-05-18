import article_classification

DATA_FILE = "./out/arizona/article_content.json"
OUTPUT_DIR = "./out/arizona/classifications"
PROCESSED_ARTICLES_FILE = "./out/arizona/processed_articles.txt"
FAILED_ARTICLES_FILE = "./out/arizona/failed_articles.txt"


if __name__ == "__main__":

    article_classification.process_articles_in_batches(DATA_FILE)
