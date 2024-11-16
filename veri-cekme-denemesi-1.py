from bs4 import BeautifulSoup
import requests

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