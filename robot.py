from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

def main():
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))

    driver.get("https://tucson.com/search/")

    # Find search bar
    search_bar = driver.find_element("id", "search-form-text")

    # Insert search terms
    search_bar.send_keys('("death*" OR "dead" OR "dying" OR "die") AND ("migrant*" OR "border")')

    # Press return
    search_bar.send_keys(Keys.RETURN)

    time.sleep(2)
    # set start date
    # click the date picker
    driver.find_element("id", "input-d1").click()
    driver.find_element("class name", "datepicker-switch").click()

    # click through to 
    year_picker = driver.find_element("class name", "datepicker-switch").click()
    year_picker = driver.find_element("class name", "datepicker-switch").click()

    # find and press prev button
    driver.find_element("class name", "prev").click()


    # find and press "2010" button

    # set max articles per page
    # article_count_dropdown

    # update search results

    while True:
        pass


if __name__ == '__main__':
    main()



