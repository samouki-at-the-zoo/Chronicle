import os
import csv
import json
import requests
import time
import random
from bs4 import BeautifulSoup
from urllib.parse import urljoin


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


def fetch_and_store_page_html(
    id: int, base_url: str, url: str, output_filename: str, max_retries=3, delta=5
):

    session = requests.Session()

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
        "Referer": base_url,
        "DNT": "1",  # Do Not Track
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
    }
    session.headers.update(headers)

    full_url = urljoin(base_url, url)

    for attempt in range(max_retries):
        try:

            delay = 4 + random.random() * 4
            print(f"Waiting {delay:.2f} seconds before request...")
            time.sleep(delay)

            print(f"Fetching article_{id} (Attempt {attempt + 1}/{max_retries})...")
            response = session.get(full_url, timeout=45)

            # If we get a 429, wait longer and retry
            if response.status_code == 429:
                retry_after = int(response.headers.get("Retry-After", 60))
                print(f"Rate limited (429). Waiting {retry_after} seconds...")
                time.sleep(retry_after)
                continue

            response.raise_for_status()

            soup = BeautifulSoup(response.text, "lxml")
            maybe_headline = soup.find("h1", {"class": "headline"})
            if not maybe_headline:
                continue

            # write_to_file(output_filename, response.text)

            return (OK, (response.text, full_url))

        except requests.exceptions.RequestException as e:
            wait_time = (2**attempt) * 3  # Exponential backoff: 3, 6, 12 seconds
            print(f"Error fetching article_{id}: {e}")
            print(f"Waiting {wait_time} seconds before retrying...")
            time.sleep(wait_time)

    print(f"Failed to fetch article_{id} after {max_retries} attempts.")
    return (ERROR, id)


def process_article_contents(id: int, file_contents: str) -> dict[str, str]:
    """
    given the contents of an html file will parse it using bs4.
    will return a single string containing the article paragraph
    """

    soup = BeautifulSoup(file_contents, "lxml")

    maybe_headline = soup.find("h1", {"class": "headline"})

    if not maybe_headline:
        print(f"\nFailed to fetch article_{id} content\n")
        return (ERROR, id)

    headline = maybe_headline.get_text().strip()
    par_containers = soup.find_all("div", {"class": "lee-article-text"})

    the_ones_we_care_about = []
    for par_container in par_containers:
        the_ones_we_care_about.append(par_container)
        if par_container == soup.find("div", {"class": "lee-article-text first-p"}):
            the_ones_we_care_about = []

    paragraphs = []
    for c in the_ones_we_care_about:
        p = c.find_all("p")
        paragraphs.extend(p)

    article_content = {
        "ID": id,
        "Headline": headline,
        "Content": " ".join(x.get_text() for x in paragraphs),
    }

    return (OK, article_content)


def pipeline(file_path: str, chunk_id: int, skips=set()):
    with open(file_path, "r") as f:
        lines = f.readlines()

    failure_ids = set()
    success_ids = set()
    with open(
        f"./out/arizona_article_contents_{chunk_id}.json", "w", encoding="utf-8"
    ) as f:

        for idx, line in enumerate(lines[1:]):
            (id, route, datetime) = line.split(",")
            id = int(id)

            if id in skips:
                continue

            res = fetch_and_store_page_html(
                id=id,
                base_url="https://www.tucson.com",
                url=route,
                output_filename=f"./article_pages/arizona_parsed/article_{id}.html",
            )

            (status, _) = res
            if status == ERROR:
                failure_ids.add(id)
                continue

            (_, (file_contents, full_url)) = res
            res = process_article_contents(id, file_contents)

            (status, _) = res
            if status == ERROR:
                failure_ids.add(id)
                continue

            (_, article_contents) = res
            article_contents["URL"] = full_url
            article_contents["Datetime"] = datetime

            print(f"\nID: {id}\tHeadline: {article_contents['Headline']}\n\n")

            json.dump(article_contents, f, ensure_ascii=False, indent=2)
            success_ids.add(id)

    return (success_ids, failure_ids)


def check_success():
    with open("./out/success_ids.txt", "r") as f:
        lines = f.readlines()

    all = set(range(1, 3601))
    skips = set(map(int, lines))

    fails = sorted(list(all.difference(skips)))

    with open("./out/fail_ids.txt", "w") as f:
        for id in fails:
            f.write(f"{id}\n")


def main():
    with open("./out/chunk_counter.txt", "r") as f:
        chunk_id = int(f.readline()) + 1

    with open("./out/success_ids.txt", "r") as f:
        lines = f.readlines()

    skips = set(map(int, lines))

    (success_ids, _) = pipeline(f"./out/article_data_arizona.csv", chunk_id, skips)

    with open("./out/success_ids.txt", "w") as f:
        f.write("\n".join(map(str, success_ids.union(skips))))

    with open("./out/chunk_counter.txt", "w") as f:
        f.write(str(chunk_id))


if __name__ == "__main__":

    all_article_contents = []
    for article in os.listdir("./article_pages/arizona_parsed/"):

        with open(f"./article_pages/arizona_parsed/{article}", "r") as f:
            id = int(article.split("_")[1].split(".")[0])
            file_contents = f.read()
            res = process_article_contents(id, file_contents)
            (status, _) = res
            if status == ERROR:
                print(f"Failed to process article_{id} content")
                continue
            (_, article_contents) = res
            (_, article_contents) = res

            article_contents["URL"] = "something"
            article_contents["Datetime"] = "sometime"
            all_article_contents.append(article_contents)

    with open("./out/arizona_article_contents_all.json", "w", encoding="utf-8") as f:
        json.dump(all_article_contents, f, ensure_ascii=False, indent=2)
        print(f"Successfully saved {len(all_article_contents)} articles to JSON file")
