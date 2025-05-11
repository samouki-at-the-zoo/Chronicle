from bs4 import BeautifulSoup
import os
import csv
from datetime import datetime as dt


def parse_houston_file(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        html_content = file.read()

    soup = BeautifulSoup(html_content, "lxml")

    articles = soup.find_all("div", {"class": "gsa-item gsa-item-regular has-photo"})

    results = []
    visited_links = set()
    for article in articles:
        first_a = article.find("a")
        link = first_a.get("href") if first_a else None

        time_element = article.find("span", {"class": "timestamp"})
        [datetime_str] = time_element.contents if time_element else None
        datetime = dt.strptime(datetime_str, "%B %d, %Y")

        if (
            link
            and datetime
            and datetime > dt(2009, 12, 31)
            and link not in visited_links
        ):
            results.append({"link": link, "datetime": datetime})
            visited_links.add(link)

    return results


def parse_arizona_file(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        html_content = file.read()

    soup = BeautifulSoup(html_content, "lxml")

    articles = soup.find_all("article")

    results = []
    visited_links = set()
    for article in articles:
        first_a = article.find("a", class_="tnt-asset-link")
        link = first_a.get("href") if first_a else None

        time_element = article.find("time")
        datetime = time_element.get("datetime") if time_element else None

        if link and datetime and link not in visited_links:
            results.append({"link": link, "datetime": datetime})
            visited_links.add(link)

    return results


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


if __name__ == "__main__":

    input_directory = "./search-results"
    output_csv = "./search-results/arizona_article_data.csv"

    process_directory(input_directory, output_csv, "ari", parse_arizona_file)
