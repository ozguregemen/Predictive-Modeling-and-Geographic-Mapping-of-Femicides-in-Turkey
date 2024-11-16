# import requests
# from bs4 import BeautifulSoup
# import pandas as pd

# def get_soup(TARGET_URL):
#     page = requests.get(TARGET_URL)
#     soup = BeautifulSoup(page.text, 'html.parser')
#     return soup

# url = "https://anitsayac.com/?year=2024"

# soup = get_soup(url)

# # 'xxy' sınıfına sahip <a> etiketlerini bul
# names = [a.text.strip() for a in soup.find_all("a", class_="xxy")]

# # Bulunan isimleri yazdır
# for name in names:
#     print(name)

from selenium import webdriver
from bs4 import BeautifulSoup
import time

# Selenium için tarayıcı başlat
driver = webdriver.Chrome()  # Ya da uygun driver'ı kullan
url = "https://anitsayac.com/?year=2024"
driver.get(url)

# Sayfanın tamamen yüklenmesi için bekle
time.sleep(5)

# Sayfanın kaynağını al
html = driver.page_source

# BeautifulSoup ile HTML analiz et
soup = BeautifulSoup(html, 'html.parser')

# 'xxy' sınıfına sahip <a> etiketlerini bul
names = [a.text.strip() for a in soup.find_all("a", class_="xxy")]

# İsimleri yazdır
for name in names:
    print(name)

# Tarayıcıyı kapat
driver.quit()
