import os
import csv
import requests
import time
import random
from bs4 import BeautifulSoup
from urllib.parse import urljoin


def fetch_html_with_respect(url, base_url, output_filename=None, max_retries=3):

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

            delay = 1 + random.random() * 4
            print(f"Waiting {delay:.2f} seconds before request...")
            time.sleep(delay)

            # Make the request
            print(f"Fetching {full_url} (Attempt {attempt + 1}/{max_retries})...")
            response = session.get(full_url, timeout=30)

            # If we get a 429, wait longer and retry
            if response.status_code == 429:
                retry_after = int(response.headers.get("Retry-After", 60))
                print(f"Rate limited (429). Waiting {retry_after} seconds...")
                time.sleep(retry_after)
                continue

            response.raise_for_status()  # Raise an exception for other 4XX/5XX responses

            # Save the raw HTML to a file if filename is provided
            if output_filename:
                with open(output_filename, "w", encoding="utf-8") as file:
                    file.write(response.text)
                print(f"Successfully saved HTML from {full_url} to {output_filename}")

            # Return the BeautifulSoup object
            return response.text

        except requests.exceptions.RequestException as e:
            wait_time = (2**attempt) * 3  # Exponential backoff: 3, 6, 12 seconds
            print(f"Error fetching {full_url}: {e}")
            print(f"Waiting {wait_time} seconds before retrying...")
            time.sleep(wait_time)

    print(f"Failed to fetch {full_url} after {max_retries} attempts.")
    return None


def process_article_contents(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        html_content = file.read()

    soup = BeautifulSoup(html_content, "html.parser")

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

    return " ".join(x.contents[0] for x in paragraphs)


def something():
    pass


def process_directory(directory_path, output_file, filename_prefix, parser_func):
    all_results = []

    for filename in os.listdir(directory_path):
        if filename.startswith(filename_prefix) and filename.endswith(".html"):
            file_path = os.path.join(directory_path, filename)
            file_results = parser_func(file_path)
            all_results.extend(file_results)

    with open(output_file, "w", newline="", encoding="utf-8") as csvfile:
        fieldnames = ["link", "datetime"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        writer.writeheader()
        for result in all_results:
            writer.writerow(result)

    print(f"Processed {len(all_results)} articles and saved to {output_file}")


if __name_Waiting 1.07 seconds before request...
Fetching https://www.houstonchronicle.com/news/houston-texas/houston/article/Dead-migrants-recovered-floating-in-Rio-Grande-17383249.php (Attempt 1/3)...
Error fetching https://www.houstonchronicle.com/news/houston-texas/houston/article/Dead-migrants-recovered-floating-in-Rio-Grande-17383249.php: 403 Client Error: Forbidden for url: https://www.houstonchronicle.com/news/houston-texas/houston/article/Dead-migrants-recovered-floating-in-Rio-Grande-17383249.php
Waiting 3 seconds before retrying...
Waiting 4.45 seconds before request...
Fetching https://www.houstonchronicle.com/news/houston-texas/houston/article/Dead-migrants-recovered-floating-in-Rio-Grande-17383249.php (Attempt 2/3)... == "__main__":

    # input_directory = "./articles"
    # output_csv = "./articles/article_data.csv"

    article_url = "/news/houston-texas/houston/article/Dead-migrants-recovered-floating-in-Rio-Grande-17383249.php"

    text = fetch_html_with_respect(
        url=article_url,
        base_url="https://www.houstonchronicle.com",
        output_filename="article_pages/houston_example.html",
    )

    # hello = process_article_contents(html_content)
