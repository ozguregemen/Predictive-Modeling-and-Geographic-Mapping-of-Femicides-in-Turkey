import csv
import sys
import pandas as pd
import codecs

try:
    sys.stdout.reconfigure(encoding='utf-8')  
except AttributeError:
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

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

df = pd.read_csv('listedeneme_2.csv')
# print(df.columns)
df = df.rename(columns={df.columns[1]: 'Name', df.columns[2]: 'Age',df.columns[3]: 'Date',df.columns[4]: 'District',df.columns[5]: 'City',df.columns[6]: 'Relation with murderer',df.columns[7]: 'Reason'})
df
# print(df.columns)
print(anitsayaci_data_deneme['Name'])
df_deneme_1 = pd.concat([anitsayaci_data_deneme['Name'],kadin_c_d_data_deneme['Ad Soyad']])
df.to_csv('df_deneme_1.csv', index=False)  