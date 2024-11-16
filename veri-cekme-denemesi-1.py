from bs4 import BeautifulSoup
import requests
import csv

def kisi(id):
    url = (f"https://anitsayac.com/{id}")
    verilist=[]
# Sayfayı indir
    response = requests.get(url)

# Sayfa içeriklerini BeautifulSoup ile parse et
    soup = BeautifulSoup(response.content, "html.parser")

# Tüm bold etiketlerini buluyoruz
    bold_tags = soup.find_all('b')


    bold_tags = soup.find_all('b')

# JSON formatına dönüştürme
# Initial values of the variables
    name = age = city = date = reason = murderer = Request_for_protection = Method_of_killing = Murderer_status = None

# Her bir bold etiketindeki metni ve sonrasındaki metni alıp ekrana yazdırıyoruz
    for tag in bold_tags:
        key = tag.text.strip(":")
        value = tag.next_sibling.strip()
        data=(f"{key},{value}")
        verilist.append(data)
        print(key)
        if key == "Ad Soyad":
            name=value
        print(name)

        if key == "Ad Soyad":
            name = value
        elif key == "Maktülün yaşı: ":
            age = value
        elif key == "İl/ilçe: ":
            city = value
        elif key == "Tarih: ":
            date = value
        elif key == "Neden öldürüldü":
            reason = value
        elif key == "Kim tarafından öldürüldü":
            murderer = value
        elif key == "Korunma talebi":
            Request_for_protection = value
        elif key == "Öldürülme şekli":
            Method_of_killing = value
        elif key == "Failin durumu: ":
            Murderer_status = value

    # Sonuçları bir tuple olarak döndür
    result = (name, age, city, date, reason, murderer, Request_for_protection, Method_of_killing, Murderer_status)
    return result





# Örnek URL (değiştir)
url = "https://anitsayac.com/"

# Sayfayı indir
response = requests.get(url)

# Sayfa içeriklerini BeautifulSoup ile parse et
soup = BeautifulSoup(response.content, "html.parser")

# body içindeki form elemanlarını bul
forms = soup.body.find_all("form")

# Her formun içindeki span'leri tara
for form in forms:
    spans = form.find_all("span")
    for span in spans:
        # Her span içindeki a etiketini bul
        link = span.find("a")
        if link:
            href = link.get("href")  # href değerini al
            name = link.get_text(strip=True)  # Metin içeriğini al
            print(f"Link: {href}, İsim: {name}")
            result=kisi(href)
            name , age ,city ,date ,reason ,murderer ,   Request_for_protection ,  Method_of_killing , Murderer_status = result

            try:
                with open('anitsayaci.csv', 'a', newline='', encoding='utf-8') as csvfile:
                    fieldnames = ['Name', 'Age', 'city/district','date', 'reason', 'murderer','Request for protection','Method of killing', 'Murderer status']
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                    # Check if the file is empty, if so, write the header row
                    if csvfile.tell() == 0:
                        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                        writer.writeheader()


                    new_data = {'Name':{name}, 'Age':{age}, 'city/district':{city},'date':{date}, 'reason':{reason}, 'murderer':{murderer},'Request for protection':{Request_for_protection},'Method of killing':{Method_of_killing} , 'Murderer status':{Murderer_status}}
                    writer.writerow(new_data)
            except:
                pass