import os
from bs4 import BeautifulSoup
from datetime import datetime as dt

ERROR = "error"
OK = "ok"


def get_article_id(path: str) -> int:
    return int(path.split("page")[1].split(".")[0])


def get_article_links():
    article_links = []
    for file in sorted(
        os.listdir("./article_pages/texas_tribune"),
        key=get_article_id,
    ):
        id = get_article_id(file)
        with open(f"./article_pages/texas_tribune/{file}", "r") as f:
            page = f.read()

        soup = BeautifulSoup(page, "lxml")

        links = soup.find_all("a", {"class": "zReHs"})

        for link in links:
            url = link.get("href")

            if url:
                article_links.append({"URL": url})
                print(f"Successfully extracted article details for ID: {id}")
            else:
                print("Error: Missing URL or date")
                continue

    with open("./out/article_data_texas.csv", "w") as f:
        f.write("ID,Route\n")
        for idx, article in enumerate(article_links, start=1):
            f.write(f"{idx},{article['URL']}\n")

    print("Successfully saved article data to article_data_texas.csv")
    return OK


def main(): ...
