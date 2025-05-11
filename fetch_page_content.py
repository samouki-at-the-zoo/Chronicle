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
            return BeautifulSoup(response.text, "html.parser")

        except requests.exceptions.RequestException as e:
            wait_time = (2**attempt) * 3  # Exponential backoff: 3, 6, 12 seconds
            print(f"Error fetching {full_url}: {e}")
            print(f"Waiting {wait_time} seconds before retrying...")
            time.sleep(wait_time)

    print(f"Failed to fetch {full_url} after {max_retries} attempts.")
    return None


if __name__ == "__main__":

    article_url = "/news/local/border/article_b384f156-dd22-11ec-8421-6b2c96a47942.html"

    soup = fetch_html_with_respect(
         url=article_url, base_url="https://tucson.com", output_filename="article_example.html"
    )
