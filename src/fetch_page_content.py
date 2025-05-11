import os
import csv
import time
import random
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

def fetch_html_with_webdriver(url, base_url, output_filename=None, max_retries=3):
    # Setup Chrome options
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--no-sandbox")
    options.add_argument("user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
    
    # Specify Chrome binary path for macOS
    # Try common locations for Chrome on macOS
    chrome_paths = ['/Applications/Arc.app/Contents/MacOS/Arc']
    
    chrome_found = False
    for path in chrome_paths:
        expanded_path = os.path.expanduser(path)
        if os.path.exists(expanded_path):
            options.binary_location = expanded_path
            chrome_found = True
            print(f"Using Chrome binary at: {expanded_path}")
            break
    
    if not chrome_found:
        print("Chrome binary not found in common locations. Please specify the exact path.")
        print("You can find it by opening Chrome, going to chrome://version, and looking at the 'Executable Path'")
        custom_path = input("Enter the full path to Chrome executable: ")
        options.binary_location = custom_path
    
    try:
        # Initialize the Chrome WebDriver
        print("Initializing Chrome WebDriver...")
        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
        
        full_url = urljoin(base_url, url)
        
        for attempt in range(max_retries):
            try:
                # Add a random delay between attempts
                delay = 1 + random.random() * 4
                print(f"Waiting {delay:.2f} seconds before request...")
                time.sleep(delay)
                
                print(f"Fetching {full_url} (Attempt {attempt + 1}/{max_retries})...")
                
                # First visit the base URL to get cookies
                driver.get(base_url)
                time.sleep(2)  # Wait for cookies to be set
                
                # Now visit the actual article
                driver.get(full_url)
                time.sleep(5)  # Wait for page to fully load
                
                # Get the page source
                html_content = driver.page_source
                
                # Save the raw HTML to a file if filename is provided
                if output_filename:
                    with open(output_filename, "w", encoding="utf-8") as file:
                        file.write(html_content)
                    print(f"Successfully saved HTML from {full_url} to {output_filename}")
                
                return html_content
                
            except Exception as e:
                wait_time = (2**attempt) * 3  # Exponential backoff
                print(f"Error fetching {full_url}: {e}")
                print(f"Waiting {wait_time} seconds before retrying...")
                time.sleep(wait_time)
        
        print(f"Failed to fetch {full_url} after {max_retries} attempts.")
        return None
    
    finally:
        # Always close the driver
        if 'driver' in locals():
            driver.quit()


def process_article_contents(html_content):
    # This function remains the same but now accepts HTML content directly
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

    return " ".join(x.get_text() for x in paragraphs)  # Changed from x.contents[0] to handle potential nested elements


# Your other functions remain the same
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


if __name__== "__main__":
    # Make sure the output directory exists
    os.makedirs("article_pages", exist_ok=True)
    
    article_url = "/news/houston-texas/houston/article/Dead-migrants-recovered-floating-in-Rio-Grande-17383249.php"

    html_content = fetch_html_with_webdriver(
        url=article_url,
        base_url="https://www.houstonchronicle.com",
        output_filename="article_pages/houston_example.html",
    )
    
    if html_content:
        # You can process the content directly if needed
        # text = process_article_contents(html_content)
        # print(text)
        print("Successfully retrieved the article!")
    else:
        print("Failed to retrieve the article.")