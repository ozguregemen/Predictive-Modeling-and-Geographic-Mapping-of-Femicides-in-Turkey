import csv
import sys
import pandas as pd
import codecs

# UTF-8 standardını ayarladık.
try:
    sys.stdout.reconfigure(encoding='utf-8')  
except AttributeError:
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

# listedeneme_1.csv dosyasını yükle
try:
    csv_path_1 = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\listedeneme_1.csv"
    anitsayaci_data_deneme = pd.read_csv(csv_path_1, encoding='utf-8')
    print("Successfully loaded femicide data from listedeneme_1.csv.")
except Exception as e:
    print(f"Error loading femicide data from listedeneme_1.csv: {e}")
    sys.exit(1)

# listedeneme_2.csv dosyasını yükle
try:
    csv_path_2 = r"C:\Users\ozgur\Documents\GitHub\python-ornek-deneme\listedeneme_2.csv"
    kadin_c_d_data_deneme = pd.read_csv(csv_path_2, encoding='utf-8')
    print("Successfully loaded femicide data from listedeneme_2.csv.")
except Exception as e:
    print(f"Error loading femicide data from listedeneme_2.csv: {e}")
    sys.exit(1)

# listedeneme_1.csv içerisindeki tüm sütunlarda temizleme yap
for col in anitsayaci_data_deneme.columns:
    anitsayaci_data_deneme[col] = anitsayaci_data_deneme[col].astype(str)
    anitsayaci_data_deneme[col] = anitsayaci_data_deneme[col].str.replace('{None}', '', regex=False)
    anitsayaci_data_deneme[col] = anitsayaci_data_deneme[col].str.replace("{'", "", regex=False)
    anitsayaci_data_deneme[col] = anitsayaci_data_deneme[col].str.replace("'}", "", regex=False)
    anitsayaci_data_deneme[col] = anitsayaci_data_deneme[col].str.strip()

# listedeneme_2.csv dosyasının sütun isimlerini düzenle
kadin_c_d_data_deneme = kadin_c_d_data_deneme.rename(columns={
    kadin_c_d_data_deneme.columns[1]: 'Name', 
    kadin_c_d_data_deneme.columns[2]: 'Age',
    kadin_c_d_data_deneme.columns[3]: 'Date',
    kadin_c_d_data_deneme.columns[4]: 'District',
    kadin_c_d_data_deneme.columns[5]: 'City',
    kadin_c_d_data_deneme.columns[6]: 'Relation with murderer',
    kadin_c_d_data_deneme.columns[7]: 'Reason'
})

# Ortak sütunları belirle
common_columns = list(set(anitsayaci_data_deneme.columns).intersection(set(kadin_c_d_data_deneme.columns)))

# Sadece ortak sütunları kullanarak birleştirme yap
df_deneme = pd.concat([
    anitsayaci_data_deneme[common_columns], 
    kadin_c_d_data_deneme[common_columns]
], ignore_index=True)

# Duplicate isimleri kaldır
df_deneme = df_deneme.drop_duplicates(subset=['Name'])
# Birleştirilmiş DataFrame'i kaydet
df_deneme.to_csv('df_deneme_1.csv', index=False)
# df_deneme_1.csv dosyasını oku
df_deneme = pd.read_csv('df_deneme_1.csv')
# Tüm sütunları boş olan satırları sil
df_deneme = df_deneme.dropna(how='all')
# İstenilen sütun sırasını belirle
desired_column_order = ['Name', 'Age', 'City', 'Date', 'Reason', 'Relation with murderer']
# Sütun sırasını değiştir
df_deneme = df_deneme[desired_column_order]
# Güncellenmiş DataFrame'i tekrar kaydet
df_deneme.to_csv('df_deneme_1.csv', index=False)