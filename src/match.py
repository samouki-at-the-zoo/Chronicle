import os
import json
from datetime import datetime

import re
import unicodedata

import pandas as pd


class MatchConfig:
    def __init__(self, data_file, output_dir, newspaper):
        self.DATA_FILE = data_file
        self.OUTPUT_DIR = output_dir
        self.NEWSPAPER = newspaper

    def __str__(self):
        """String representation showing all config values"""
        return f"Config(DATA_FILE={self.DATA_FILE}, OUTPUT_DIR={self.OUTPUT_DIR}, NEWSPAPER={self.NEWSPAPER})"


def slugify(text):
    text = str(text).lower()
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[\s]+", "-", text)
    text = re.sub(r"[^a-z0-9-]", "", text)
    text = text.strip("-")
    return text


to_date = lambda x: datetime.strptime(x[:19], "%Y-%m-%dT%H:%M:%S").strftime("%d-%m-%Y")

to_labels = lambda x: {f"Label_{i+1}": 1 if i in x else 0 for i in range(10)}


def process_classifications(config):
    with open(config.DATA_FILE, "r") as f:
        all_articles = json.load(f)

    article_map = {
        article["ID"]: {
            "Headline": article["Headline"],
            "Date": to_date(article["Datetime"]),
        }
        for article in all_articles
    }

    all_classifications = []
    for file in sorted(os.listdir(config.OUTPUT_DIR)):
        if file.startswith("batch_"):
            with open(f"{config.OUTPUT_DIR}/{file}", "r") as tmp:
                try:
                    batch_classifications = json.load(tmp)
                    if type(batch_classifications) == type([]):
                        all_classifications.extend(batch_classifications)
                except json.JSONDecodeError:
                    print(f"Error decoding JSON from file: {file}")
                    continue

    processed_data = [
        {
            "ID": f"{slugify(config.NEWSPAPER)}_{a['ID']}",
            "Newspaper": config.NEWSPAPER,
            "Headline": article_map[a["ID"]]["Headline"],
            "Date": article_map[a["ID"]]["Date"],
            **to_labels(a["Classifications"]),
        }
        for a in all_classifications
    ]

    pd.DataFrame(processed_data).to_csv(f"{config.OUTPUT_DIR}/output.csv", index=False)
