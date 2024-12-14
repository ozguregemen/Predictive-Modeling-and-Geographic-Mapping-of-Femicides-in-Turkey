import csv
import sys
import pandas as pd
import codecs

# UTF-8 standardını ayarladık.

try:
    sys.stdout.reconfigure(encoding='utf-8')  
except AttributeError:
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

# CSV dosyalarımızı import ettik.
try:
    csv_path_1 = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\listedeneme_1.csv"
    anitsayaci_data_deneme = pd.read_csv(csv_path_1, encoding='utf-8')
    print("Successfully loaded femicide data from CSV.")
except Exception as e:
    print(f"Error loading femicide data from CSV: {e}")
    sys.exit(1)

try:
    csv_path_2 = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\listedeneme_2.csv"
    kadin_c_d_data_deneme = pd.read_csv(csv_path_2, encoding='utf-8')
    print("Successfully loaded femicide data from CSV.")
except Exception as e:
    print(f"Error loading femicide data from CSV: {e}")
    sys.exit(1)

# print(anitsayaci_data_deneme.tail(5))
# print(kadin_c_d_data_deneme.tail(5))

# listedeneme_1.csv dosyalarındaki süslü parantez ve kesme işaretlerini kaldıran for döngüsünü yazdık.

for col in anitsayaci_data_deneme.columns:
    # Sütun tipini string olarak ele al (eğer değilse)
    anitsayaci_data_deneme[col] = anitsayaci_data_deneme[col].astype(str)
    # {None} değerlerini kaldır
    anitsayaci_data_deneme[col] = anitsayaci_data_deneme[col].str.replace('{None}', '', regex=False)
    # Tüm satırlarda '{' ve '}' karakterlerini kaldır
    anitsayaci_data_deneme[col] = anitsayaci_data_deneme[col].str.replace("{'", "", regex=False)
    anitsayaci_data_deneme[col] = anitsayaci_data_deneme[col].str.replace("'}", "", regex=False)
    # İsterseniz ayrıca trim uygulayabilirsiniz:
    anitsayaci_data_deneme[col] = anitsayaci_data_deneme[col].str.strip()

# Boş (None temizlendikten sonra boş kalan) satırları düşür
anitsayaci_data_deneme = anitsayaci_data_deneme[anitsayaci_data_deneme['Name'] != '']

# listedeneme_2.csv dosyasındaki sütunların ismini güncelledik.
df = pd.read_csv('listedeneme_2.csv')
# print(df.columns)
df = df.rename(columns={df.columns[1]: 'Name', df.columns[2]: 'Age',df.columns[3]: 'Date',df.columns[4]: 'District',df.columns[5]: 'City',df.columns[6]: 'Relation with murderer',df.columns[7]: 'Reason'})
df
# print(df.columns)

# İki dataframe'i birleştirdik.
df_deneme_1 = pd.concat([anitsayaci_data_deneme['Name'],kadin_c_d_data_deneme['Ad Soyad']])
# 'Name' sütununu eklemek için bir DataFrame olarak kaydediyoruz.
df_deneme_1 = pd.DataFrame(df_deneme_1, columns=['Name'])
#Listedeki kesişen ifadeleri kaldırdık.
df_deneme_1 = df_deneme_1.drop_duplicates(subset=['Name'])
# Birleştirdiğimiz dataframeleri df_deneme_1.csv dosyasına kaydettik.
df_deneme_1.to_csv('df_deneme_1.csv', index=False) 