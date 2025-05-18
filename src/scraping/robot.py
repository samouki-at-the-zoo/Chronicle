from urllib.robotparser import RobotFileParser
from urllib.parse import urljoin


def check_robots_txt(url):
    rp = RobotFileParser()
    rp.set_url(urljoin(url, "/robots.txt"))
    rp.read()
    return rp.can_fetch("*", url)


if check_robots_txt("https://www.houstonchronicle.com"):
    print("Scraping is allowed!")
else:
    print("Scraping is not allowed by robots.txt!")
