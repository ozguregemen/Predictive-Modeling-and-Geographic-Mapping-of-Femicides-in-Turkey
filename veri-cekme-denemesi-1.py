import requests
from bs4 import BeautifulSoup
import pandas as pd

url = "https://anitsayac.com/?year=2024"
response = requests.get(url)
html_icerigi = response.content
soup = BeautifulSoup(html_icerigi, "html.parser")
isim = soup.find_all("span", attrs={"Class":"mygroup"})
print(isim)