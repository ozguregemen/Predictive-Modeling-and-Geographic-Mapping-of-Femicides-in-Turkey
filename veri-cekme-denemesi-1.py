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

# Her bir bold etiketindeki metni ve sonrasındaki metni alıp ekrana yazdırıyoruz
    for tag in bold_tags:
        key = tag.text.strip(":")
        value = tag.next_sibling.strip()
        data=(f"{value}")
        verilist.append(data)
        
        
    return verilist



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
            veri=kisi(href)
            print(veri)
            try:
                with open('data.csv','a',newline='',encoding='utf-8') as csvfile:
                    fieldnames = ['Name', 'Age', 'city/district','date', 'reason', 'murderer','Request for protection','Method of killing', 'Murderer status']
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

                    new_data = {'Name':{veri[0]}, 'Age':{veri[1]}, 'city/district':{veri[2]},'date':{veri[3]}, 'reason':{veri[4]}, 'murderer':{veri[5]},'Request for protection':{veri[6]},'Method of killing':{veri[7]} , 'Murderer status':{veri[8]}}
                    writer.writerow(new_data)
            except:
                pass