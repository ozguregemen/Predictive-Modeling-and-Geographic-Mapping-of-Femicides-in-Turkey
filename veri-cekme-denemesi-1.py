import requests
from bs4 import BeautifulSoup
import pandas as pd

# url = "https://anitsayac.com/?year=2024"
# response = requests.get(url)
# html_icerigi = response.content
# soup = BeautifulSoup(html_icerigi, "html.parser")
# isim = soup.find_all("span", attrs={"Class":"xxy"})
# print(isim)

def get_soup(TARGET_URL):
    page = requests.get(TARGET_URL)
    soup = BeautifulSoup(page.text, 'html.parser')
    return soup


url = "https://www.bilative.net/sisterslab/web_scraping"

soup = get_soup(url)
print (soup)