from bs4 import BeautifulSoup
import requests
import csv

def person(id):
    url = (f"https://anitsayac.com/{id}")
    verilist=[]
# We have downloaded all the necessary data on the website.
    response = requests.get(url)

# We have parsed the website contents by using BeautifulSoup.
    soup = BeautifulSoup(response.content, "html.parser")

# We have found all the bold tags.
    bold_tags = soup.find_all('b')


    bold_tags = soup.find_all('b')

# We have converted them to JSON format.
# We have defined the initial values of the variables.
    name = age = city = date = reason = Relation_with_murderer = Request_for_protection = Method_of_killing = Murderer_status = None

# We took the text from each bold tag and the text afterward and printed it to the console.
    for tag in bold_tags:
        key = tag.text.strip(":")
        value = tag.next_sibling.strip()
        data=(f"{key},{value}")
        verilist.append(data)
        print(key)
        if key == "Name":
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
            Relation_with_murderer = value
        elif key == "Korunma talebi":
            Request_for_protection = value
        elif key == "Öldürülme şekli":
            Method_of_killing = value
        elif key == "Failin durumu: ":
            Murderer_status = value

    # We returned the data results as a tuple.
    result = (name, age, city, date, reason, Relation_with_murderer, Request_for_protection, Method_of_killing, Murderer_status)
    return result


# Sample URL
url = "https://anitsayac.com/"

# We have downloaded all the necessary data on the website.
response = requests.get(url)

# We have parsed the website contents by using BeautifulSoup.
soup = BeautifulSoup(response.content, "html.parser")

# We have found the form elements inside the body.
forms = soup.body.find_all("form")

# We scanned the spans within each form.
for form in forms:
    spans = form.find_all("span")
    for span in spans:
        # We found the "a" tag inside each span.
        link = span.find("a")
        if link:
            href = link.get("href")  # We got the href value.
            name = link.get_text(strip=True)  # We got the text content.
            print(f"Link: {href}, Name: {name}")
            result=person(href)
            name , age ,city ,date ,reason , Relation_with_murderer , Request_for_protection ,  Method_of_killing , Murderer_status = result

            try:
                with open('anitsayaci.csv', 'a', newline='', encoding='utf-8') as csvfile:
                    fieldnames = ['Name', 'Age', 'City','Date', 'Reason', 'Relation with murderer','Request for protection','Method of killing', 'Murderer status']
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                    # We verified whether the file is empty. If it is, we added the header row.
                    if csvfile.tell() == 0:
                        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                        writer.writeheader()


                    new_data = {'Name':{name}, 'Age':{age}, 'City':{city},'Date':{date}, 'Reason':{reason}, 'Relation with murderer':{Relation_with_murderer},'Request for protection':{Request_for_protection},'Method of killing':{Method_of_killing} , 'Murderer status':{Murderer_status}}
                    writer.writerow(new_data)
            except:
                pass


translation_dict = {
    "Reşit": "Adult",
    "Reşit Değil": "Minor",
    "Boşanma Talebi": "Divorce Request",
    "Tartışma": "Argument",
    "Kocası": "Husband",
    "Tanımadığı Birisi": "Unknown Person",
    "Tespit Edilemeyen": "Not Identifiable",
    "Ateşli Silah": "Firearm",
    "Kesici Alet": "Sharp Object",
    "Boğularak": "Strangulation",
    "İntihar": "Suicide",
    "Tutuklu": "Arrested",
    "Nefret Suçu": "Hate Crime",
    "Reddedilme": "Rejection",
    "Akrabasını Korumaya Çalışırken":"While Trying to Save Her Relative",
    "Maganda Kurşunu": "Stray Bullet",
    "Kıskançlık" : "Jealousy",
    "Eski Sevgilisi" : "Her Ex-Boyfriend",
    "Eski Dini Nikahlı Eşi" : "Her Ex-Husband",
    "Darp": "Battery",
    "Yüksek Düşme": "Fall Off",
    "Asılarak" : "By Hanging",
    "İntihara Teşebbüs": "Suicide Attempt",
    "Cinsel İstismar" : "Sexual Abuse",
    "Abisini Korumaya Çalışırken" : "While Trying To Protect Her Brother",
    "Acı Çekmesin Diye" : "To End Her Pain",
    "Akrabasını Korumaya Çalışırken" : "While Trying To Protect Her Relative",
    "Ailesinden İzinsiz Evlendiği İçin : "Marriage Without The Approval Of The Family",
    "Ailevi Nedenler" : "Familial Reasons",
    "
    
    
}
