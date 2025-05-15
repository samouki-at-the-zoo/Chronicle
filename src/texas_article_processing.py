import os
import requests
import time
import random
import json
from bs4 import BeautifulSoup
from datetime import datetime as dt
from urllib.parse import urljoin
from utils import write_to_file, ERROR, OK


BASE_URL = "https://www.texastribune.org"


def get_article_id(path: str) -> int:
    return int(path.split("page")[1].split(".")[0])


def get_article_links():
    article_links = []
    for file in sorted(
        os.listdir("./article_pages/texas_tribune_links"),
        key=get_article_id,
    ):
        id = get_article_id(file)
        with open(f"./article_pages/texas_tribune_links/{file}", "r") as f:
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

    with open("./out/texas/article_data_texas.csv", "w") as f:
        f.write("ID,Route\n")
        for idx, article in enumerate(article_links, start=1):
            f.write(f"{idx},{article['URL']}\n")

    print("Successfully saved article data to article_data_texas.csv")
    return OK


def fetch_and_store_page_html(id: int, full_url: str, max_retries=3):

    session = requests.Session()

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
        "Referer": BASE_URL,
        "DNT": "1",  # Do Not Track
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
    }
    session.headers.update(headers)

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
            maybe_headline = soup.find("h1", {"itemprop": "headline"})
            if not maybe_headline:
                print(f"Error: {id} is not an article")
                write_to_file(
                    f"article_pages/texas_tribune_parsed/article_{id}.html",
                    response.text,
                )
                return (ERROR, id)

            return (OK, (response.text, full_url))

        except requests.exceptions.RequestException as e:
            wait_time = (2**attempt) * 3  # Exponential backoff: 3, 6, 12 seconds
            print(f"Error fetching article_{id}: {e}")
            print(f"Waiting {wait_time} seconds before retrying...")
            time.sleep(wait_time)

    print(f"Failed to fetch article_{id} after {max_retries} attempts.")
    return (ERROR, id)


def process_article(id: int, page_content: str, full_url: str):
    soup = BeautifulSoup(page_content, "lxml")

    maybe_headline = soup.find("h1", {"itemprop": "headline"})
    maybe_date = soup.find("time", {"class": "byline--item"})

    ps = soup.find_all("p", {"class": "t-copy t-links-underlined t-align-left"})
    if maybe_headline and maybe_date and len(ps) > 0:
        headline = maybe_headline.get_text(strip=True)
        datetime = dt.strptime(
            maybe_date["datetime"].strip(), "%a, %d %b %Y %H:%M:%S %z"
        )
        content = " ".join(p.get_text(strip=True) for p in ps)

        article_data = {
            "ID": id,
            "Headline": headline,
            "Content": content,
            "URL": full_url,
            "Datetime": datetime,
        }

        print(f"Successfully processed article_{id}")
        return (OK, article_data)
    else:
        print("Error: Missing headline or date")
        return (ERROR, id)


def pipeline(chunk_id: int, skips=set()):
    with open("./out/texas/article_data.csv", "r") as f:
        lines = f.readlines()

    failure_ids = set()
    success_ids = set()
    with open(
        f"./out/texas/article_contents_{chunk_id}.json", "w", encoding="utf-8"
    ) as f:
        visited_links = set()
        for _, line in enumerate(lines[1:]):
            (id, full_url) = map(lambda x: x.strip(), line.split(","))
            id = int(id)

            if id in skips:
                continue

            res = fetch_and_store_page_html(id=id, full_url=full_url)

            (status, _) = res
            if status == ERROR:
                failure_ids.add(id)
                continue

            (_, (file_contents, full_url)) = res
            res = process_article(id, file_contents, full_url)

            (status, _) = res
            if status == ERROR:
                failure_ids.add(id)
                continue

            (_, article_contents) = res

            if (
                article_contents["Datetime"].year < 2010
                or article_contents["URL"] in visited_links
            ):
                print(f"Skipping article_{id}")
                continue

            print(f"\nID: {id}\tHeadline: {article_contents['Headline']}\n\n")

            article_contents["Datetime"] = article_contents["Datetime"].isoformat()
            json.dump(article_contents, f, ensure_ascii=False, indent=2)
            success_ids.add(id)

    return (success_ids, failure_ids)


def main():
    # base_url = "https://www.texastribune.org"
    # # url = "/2022/06/28/texas-migrant-deaths-smuggling/"
    # url = "/about/staff/julian-aguilar/?page=48"
    # full_url = urljoin(base_url, url)
    # output_filename = "./article_pages/texas_tribune_parsed/article_1.html"

    # id = 42
    # res = fetch_and_store_page_html(id, base_url, full_url, output_filename)
    # (status, _) = res
    # if status == ERROR:
    #     print("Error fetching article")
    #     return
    # # with open("./article_pages/texas_tribune_parsed/article_1.html", "r") as f:
    # #     page = f.read()

    # (_, (page, full_url)) = res
    # process_article(id, page, full_url)

    with open("./out/texas/chunk_counter.txt", "r") as f:
        chunk_id = int(f.readline()) + 1

    with open("./out/texas/success_ids.txt", "r") as f:
        lines = f.readlines()

    skips = set(map(int, lines))

    (success_ids, fail_ids) = pipeline(chunk_id, skips)

    with open("./out/texas/success_ids.txt", "w") as f:
        f.write("\n".join(map(str, success_ids.union(skips))))

    with open("./out/texas/fail_ids.txt", "w") as f:
        f.write("\n".join(map(str, fail_ids)))

    with open("./out/texas/chunk_counter.txt", "w") as f:
        f.write(str(chunk_id))
