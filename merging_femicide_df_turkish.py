import pandas as pd                  # Import the pandas library for data manipulation and analysis.
import sys                           # Import the sys library to handle system-specific parameters and functions.
import codecs                        # Import the codecs library for handling file encoding and decoding.
import unicodedata                   # Import the unicodedata library to normalize and manage Unicode strings.
from datetime import timedelta       # Import the timedelta class from the datetime module for date arithmetic and time differences.
import time                          # Import the time module to measure execution time and add time-based functionality.
from difflib import SequenceMatcher  # Import SequenceMatcher from the difflib module to compare sequences and measure similarity.

# We have setted up the UTF-8 standard.
try:
    sys.stdout.reconfigure(encoding='utf-8')  
except AttributeError:
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

# city_mapping dictionary for city name normalization.
city_mapping = {
    # Standard city mappings 
    'adana': 'Adana', 'Adana': 'Adana',
    'adıyaman': 'Adıyaman', 'Adıyaman': 'Adıyaman', 'Adiyaman': 'Adıyaman',
    'afyon': 'Afyonkarahisar', 'Afyon': 'Afyonkarahisar',
    'afyonkarahisar': 'Afyonkarahisar', 'Afyonkarahisar': 'Afyonkarahisar',
    'ağrı': 'Ağrı', 'Ağrı': 'Ağrı', 'Agri': 'Ağrı',
    'agrı': 'Ağrı', 'Agrı': 'Ağrı', 'Doğu Beyazıt' : 'Ağrı',
    'Aksaray':'Aksaray',
    'amasya': 'Amasya', 'Amasya': 'Amasya',
    'ankara': 'Ankara', 'Ankara': 'Ankara',
    'ankarae': 'Ankara', 'Ankarae': 'Ankara', 'Polatlı' : 'Ankara', 'Sincan' : 'Ankara',
    'antalya': 'Antalya', 'Antalya': 'Antalya', 'Kaş':'Antalya', 'Alanya':'Antalya', 'Aksu': 'Antalya', 'Gazipaşa' : 'Antalya',
    'Ardahan' : 'Ardahan',
    'artvin': 'Artvin', 'Artvin': 'Artvin',
    'aydın': 'Aydın', 'Aydın': 'Aydın', 'Aydin': 'Aydın', 'Kuşadası': 'Aydın',
    'Didim': 'Aydın', 'Ayden': 'Aydın', 'Çine' : 'Aydın', 
    'balıkesir': 'Balıkesir', 'Balıkesir': 'Balıkesir', 'Balikesir': 'Balıkesir', 
    'Ayvalık': 'Balıkesir', 'Edremit' : 'Balıkesir',
    'Bartın': 'Bartın', 'Bartin': 'Bartın',
    'Batman': 'Batman',
    'Bayburt': 'Bayburt',
    'bilecik': 'Bilecik', 'Bilecik': 'Bilecik',
    'bingöl': 'Bingöl', 'Bingöl': 'Bingöl', 'Bingol': 'Bingöl',
    'bingöl': 'Bingöl',
    'bitlis': 'Bitlis', 'Bitlis': 'Bitlis',
    'bolu': 'Bolu', 'Bolu': 'Bolu',
    'burdur': 'Burdur', 'Burdur': 'Burdur',
    'bursa': 'Bursa', 'Bursa': 'Bursa', 'Gemlik' : 'Bursa',
    'çanakkale': 'Çanakkale', 'Çanakkale': 'Çanakkale', 'Canakkale': 'Çanakkale', 'Lapseki' : 'Çanakkale',
    'çankırı': 'Çankırı', 'Çankırı': 'Çankırı', 'Çankiri': 'Çankırı', 'Cankırı': 'Çankırı',
    'çorum': 'Çorum', 'Çorum': 'Çorum', 'Corum': 'Çorum', 'Osmancık': 'Çorum',
    'denizli': 'Denizli', 'Denizli': 'Denizli',
    'diyarbakır': 'Diyarbakır', 'Diyarbakır': 'Diyarbakır', 'Diyarbakir': 'Diyarbakır', 
    'Diyarbaır' : 'Diyarbakır', 'Ergani' : 'Diyarbakır',
    'düzce': 'Düzce', 'Düzce': 'Düzce', 'Duzce': 'Düzce',
    'edirne': 'Edirne', 'Edirne': 'Edirne', 'Keşan' : 'Edirne',
    'elazığ': 'Elazığ', 'Elazığ': 'Elazığ', 'Elazig': 'Elazığ', 'Ekazığ' : 'Elazığ', 'Elazıg' : 'Elazığ',
    'erzincan': 'Erzincan', 'Erzincan': 'Erzincan',
    'erzurum': 'Erzurum', 'Erzurum': 'Erzurum',
    'eskişehir': 'Eskişehir', 'Eskişehir': 'Eskişehir', 'Eskisehir': 'Eskişehir',
    'gaziantep': 'Gaziantep', 'Gaziantep': 'Gaziantep', 'Gazianteop': 'Gaziantep',
    'giresun': 'Giresun', 'Giresun': 'Giresun',
    'gümüşhane': 'Gümüşhane', 'Gümüşhane': 'Gümüşhane', 'Gumushane': 'Gümüşhane', 'Gümüshane' : 'Gümüşhane',
    'hakkari': 'Hakkari', 'Hakkari': 'Hakkari', 'Hakkâri' : 'Hakkari',
    'hatay': 'Hatay', 'Hatay': 'Hatay',
    'ığdır': 'Iğdır', 'Iğdır': 'Iğdır', 'Igdir': 'Iğdır', 'İğdır':'Iğdır', 'Iğdır' : 'Iğdır',
    'ısparta': 'Isparta', 'Isparta': 'Isparta', 'İsparta' : 'Isparta', 'Eğirdir' : 'Isparta',
    'istanbul': 'İstanbul', 'Istanbul': 'İstanbul', 'Sultangazi': 'İstanbul', 'Tuzla': 'İstanbul', 'Maltepe' : 'İstanbul',
    'İsstanbul' : 'İstanbul', 'Küçükçekmece': 'İstanbul', 'Arnavutköy' : 'İstanbul', 'Silivri' : 'İstanbul',
    'izmir': 'İzmir', 'Izmir': 'İzmir', 'Çiğli' : 'İzmir', 'Torbalı' : 'İzmir', 'Buca' : 'İzmir', 
    'Ödemiş' : 'İzmir', 'İzmi̇R' : 'İzmir',
    'kahramanmaraş': 'Kahramanmaraş', 'Kahramanmaraş': 'Kahramanmaraş', 
    'K. Maras': 'Kahramanmaraş', 'Kahrmanmaraş' : 'Kahramanmaraş',
    'karabük': 'Karabük', 'Karabük': 'Karabük', 'Karabuk': 'Karabük', 'Safranbolu' : 'Karabük',
    'karaman': 'Karaman', 'Karaman': 'Karaman',
    'kars': 'Kars', 'Kars': 'Kars',
    'kastamonu': 'Kastamonu', 'Kastamonu': 'Kastamonu', 'Kastomonu': 'Kastamonu',
    'kayseri': 'Kayseri', 'Kayseri': 'Kayseri',
    'kırıkkale': 'Kırıkkale', 'Kırıkkale': 'Kırıkkale', 'Kırııkkale': 'Kırıkkale', 'Kinkkale' : 'Kırıkkale',
    'kırklareli': 'Kırklareli', 'Kırklareli': 'Kırklareli', 'Kirklareli': 'Kırklareli', 'Kırlareli' : 'Kırklareli',
    'Kırşehir' : 'Kırşehir', 'Kirsehir' : 'Kırşehir',
    'kilis': 'Kilis', 'Kilis': 'Kilis',
    'kocaeli': 'Kocaeli', 'Kocaeli': 'Kocaeli', 'Karamürsel': 'Kocaeli', 'İzmit': 'Kocaeli', 'Gebze':'Kocaeli', 'İzmit': 'Kocaeli', 'izmit': 'Kocaeli', 'Izmit': 'Kocaeli',
    'Konya':'Konya',
    'kütahya': 'Kütahya', 'Kütahya': 'Kütahya', 'Kutahya': 'Kütahya',
    'malatya': 'Malatya', 'Malatya': 'Malatya',
    'manisa': 'Manisa', 'Manisa': 'Manisa', 'Saruhan':'Manisa', 'Akhisar' : 'Manisa',
    'mardin': 'Mardin', 'Mardin': 'Mardin', 'Nusaybin' : 'Mardin', 'Mazıdağı':'Mardin', 'Mardın' : 'Mardin',
    'mersin': 'Mersin', 'Mersin': 'Mersin',
    'muğla': 'Muğla', 'Muğla': 'Muğla', 'Mugla': 'Muğla', 'Fetyhiye' : 'Muğla', 'Orhaniye' :'Muğla',
    'Marmaris' : 'Muğla', 'Bodrum' : 'Muğla', 'Fethiye' : 'Muğla', 'Fetihiye' : 'Muğla', 'Datça' : 'Muğla',
    'muş': 'Muş', 'Muş': 'Muş', 'Mus' : 'Muş',
    'nevşehir': 'Nevşehir', 'Nevşehir': 'Nevşehir', 'Nevsehir': 'Nevşehir',
    'niğde': 'Niğde', 'Niğde': 'Niğde', 'Nigde':'Niğde',
    'ordu': 'Ordu', 'Ordu': 'Ordu', 'Fatsa' : 'Ordu',
    'osmaniye': 'Osmaniye', 'Osmaniye': 'Osmaniye',
    'rize': 'Rize', 'Rize': 'Rize',
    'sakarya': 'Sakarya', 'Sakarya': 'Sakarya', 'Adapazarı': 'Sakarya', 'Akyazı':'Sakarya',
    'samsun': 'Samsun', 'Samsun': 'Samsun',
    'şanlıurfa': 'Şanlıurfa', 'Şanlıurfa': 'Şanlıurfa', 'Sanliurfa': 'Şanlıurfa', 
    'urfa' : 'Şanlıurfa', 'Urfa':'Şanlıurfa', 'Siverek':'Şanlıurfa',
    'siirt': 'Siirt', 'Siirt': 'Siirt',
    'sinop': 'Sinop', 'Sinop': 'Sinop',
    'sivas': 'Sivas', 'Sivas': 'Sivas',
    'şırnak': 'Şırnak', 'Şırnak': 'Şırnak', 'Sirnak': 'Şırnak',
    'tekirdağ': 'Tekirdağ', 'Tekirdağ': 'Tekirdağ', 'Tekirdag': 'Tekirdağ', 'Çorlu' : 'Tekirdağ',
    'tokat': 'Tokat', 'Tokat': 'Tokat',
    'trabzon': 'Trabzon', 'Trabzon': 'Trabzon',
    'tunceli': 'Tunceli', 'Tunceli': 'Tunceli', 'Dersim':'Tunceli',
    'uşak': 'Uşak', 'Uşak': 'Uşak', 'Usak': 'Uşak',
    'van': 'Van', 'Van': 'Van',
    'yalova': 'Yalova', 'Yalova': 'Yalova',
    'yozgat': 'Yozgat', 'Yozgat': 'Yozgat',
    'zonguldak': 'Zonguldak', 'Zonguldak': 'Zonguldak', 'Zinguldak': 'Zonguldak', 'Ereğli': 'Unknown',
    'Devrek' : 'Zonguldak'
}

# Log file path to see the matching results.
matched_log_file = "log_matched.txt"
unmatched_log_file = "log_unmatched.txt"

# Pairs of records checked by hand (same person / different people). See load_manual_decisions.
manual_decisions_file = "manual_match_decisions.csv"

# Cleaning the log file for every restart of the code.
with open("log_matched.txt", "w", encoding="utf-8") as file:
    file.write("[INFO] Matched records log initialized.\n")
    file.write("\n")

with open("log_unmatched.txt", "w", encoding="utf-8") as file:
    file.write("[INFO] Unmatched records log initialized.\n")
    file.write("\n")

# The Necessary Functions

def clean_columns(data):
    # Cleans the columns of a DataFrame by removing unwanted characters and formatting the data.
    for col in data.columns:
        # Convert all column values to strings for uniform processing.
        data[col] = (
            data[col]
            .astype(str)                             # Ensure all values are treated as strings.
            .str.replace('{', '', regex=False)       # Remove opening curly braces.
            .str.replace('}', '', regex=False)       # Remove closing curly braces.
            .str.replace('{None}', '', regex=False)  # Remove '{None}' placeholders.
            .str.replace("'", '', regex=False)       # Remove single quotes from values.
            .str.replace('\\xa0', ' ', regex=False)  # A non-breaking space that was saved as the text "\\xa0".
            .str.replace('\\x13', '', regex=False)   # Stray control characters that were saved as text.
            .str.replace('\\x01', '', regex=False)
            .str.strip()                             # Trim leading and trailing whitespace.
        )
    return data

def save_to_csv(data, path, message):
    # Save the DataFrame to the specified CSV file with UTF-8 encoding.
    data.to_csv(path, index=False, encoding='utf-8')
    # Print the provided confirmation message.
    print(message)

def sort_by_date(data, date_column):
    # Check if the specified date column exists in the DataFrame.
    if date_column not in data.columns:
        print(f"Error: '{date_column}' column is missing in the data.")
        sys.exit(1)     # Exit the program if the column is not found.
    
    # Convert the date column to datetime format, handling invalid formats as NaT.
    data[date_column] = pd.to_datetime(data[date_column], format='%d/%m/%Y', errors='coerce')

    # Sort the DataFrame in descending order by the date column.
    data.sort_values(by=date_column, ascending=False, inplace=True)

    # Reformat the date column back to the original string format (DD/MM/YYYY).
    data[date_column] = data[date_column].dt.strftime('%d/%m/%Y')
    
    return data

folded_city_mapping = {}

def normalize_city_name(city):
    # Normalize the city names.
    if not isinstance(city, str) or city.lower() in ["none", "null", "nan", ""]:
        return "Unknown"

    # Compare without case/accent differences so that "İZMİR", "izmir" and "Izmır" all match.
    if not folded_city_mapping:
        folded_city_mapping.update({fold_name(known): province for known, province in city_mapping.items()})

    city = city.strip("{}' ").strip()
    fallback = unicodedata.normalize('NFKC', city).title().replace('\u0307', '')
    return folded_city_mapping.get(fold_name(city), fallback)

def apply_normalization(df, column_name='City'):
    # Apply normalization and city_map to a DataFrame.
    df[column_name] = df[column_name].apply(normalize_city_name)
    return df

def extract_name_parts(name):
    # Splits the Name column into first name and last name.
    if not isinstance(name, str) or name.strip() == "":
        return "", ""  # Returns empty values if the name is invalid.
    
    parts = name.split()
    if len(parts) > 1:
        first_name = " ".join(parts[:-1])  # All except the last word are considered the first name.
        last_name = parts[-1]              # The last word is considered the last name
    else:
        first_name = parts[0]              # If only one word exists, it is considered the first name
        last_name = ""                     # No last name
    return first_name.strip(), last_name.strip()

def split_name_column(df):
    # Splits the Name column into Name and Surname columns.
    # Handles Name and Surname appropriately in cases of abbreviations.
    def process_name(name):
        if not isinstance(name, str) or name.strip() == "":
            return "", ""  # Returns empty values if the name is invalid
        
        parts = name.split()
        if len(parts) == 1 and '.' in parts[0]:             # Returns empty values if the name is invalid
            initials = parts[0].split('.')
            initials = [i + "." for i in initials if i]     # Add a dot to each letter
            if len(initials) == 2:
                return initials[0], initials[1]
            return initials[0], ""
        elif len(parts) > 1:
            first_name = " ".join(parts[:-1])               # All except the last word are considered the first name
            last_name = parts[-1]                           # The last word is considered the surname
        else:
            first_name = parts[0]
            last_name = ""
        return first_name.strip(), last_name.strip()
    
    df[['Name', 'Surname']] = df['Name'].apply(
        lambda x: pd.Series(process_name(x))
    )
    return df

def resolve_last_name(row1, row2):
    # Chooses the last name by preferring the longer or non-empty one.
    last_name1 = row1.get("Surname", "")
    last_name2 = row2.get("Surname", "")

    if pd.isna(last_name1) or last_name1 in ["Unknown", "", None]:
        return last_name2
    if pd.isna(last_name2) or last_name2 in ["Unknown", "", None]:
        return last_name1

    # If both are non-empty, choose the longer one
    return last_name1 if len(last_name1) >= len(last_name2) else last_name2

def reorder_columns(df):

    # Reorders the columns of the DataFrame for consistent organization.
    columns = ['Name', 'Surname', 'Age', 'City', 'Date', 'Reason', 'Relation with murderer', 'Request for protection' ,'Method of killing', 'Murderer status']
    return df[columns]

def date_within_tolerance_vectorized(df1, df2, date_column, tolerance_days=2):
    # Performs a vectorized date tolerance check.
    df1[date_column] = pd.to_datetime(df1[date_column], format="%d/%m/%Y", errors="coerce")
    df2[date_column] = pd.to_datetime(df2[date_column], format="%d/%m/%Y", errors="coerce")
    
    df1_start = df1[date_column] - timedelta(days=tolerance_days)
    df1_end = df1[date_column] + timedelta(days=tolerance_days)

    return df1_start, df1_end

def is_similar(a, b, threshold=0.8):
    """Check if two strings are similar using SequenceMatcher."""
    if not a or not b:  # Return False for empty values.
        return False
    return SequenceMatcher(None, a.lower(), b.lower()).ratio() > threshold

def normalize_text(text):
    # Normalize the Turkish unique characters.
    if not isinstance(text, str):
        return text
    text = text.strip().lower()
    translation_table = str.maketrans("çğıöşü", "cgiosu")
    return text.translate(translation_table)

def resolve_age(age1, age2):
    # Prefer a numeric age, then an adult/minor label, then "Unknown". -1 marks a missing age.
    def missing(age):
        return pd.isna(age) or str(age).strip() in ("Unknown", "", "None", "-1")

    def numeric(age):
        return str(age).strip().isdigit()

    if missing(age1):
        return "Unknown" if missing(age2) else age2
    if missing(age2):
        return age1
    if numeric(age1) and numeric(age2):
        return max(int(age1), int(age2))  # If both are numeric, return the larger value.
    return age2 if numeric(age2) else age1

def is_unknown(value):
    # "Unknown", "Tespit Edilemeyen", "Bilinmiyor", "Belirtilmemiş" and their misspellings.
    text = fold_name(value)
    return text == "" or text.startswith(("unknown", "none", "nan", "tespit", "tesbit", "bilinm", "belirtil"))

def resolve_city(city1, city2):
    # Selects the most accurate city value when merging records.

    # If city1 is invalid, return city2.
    if pd.isna(city1) or city1 in ["Unknown", "", None]:
        return city2
    # If city2 is invalid, return city1.
    if pd.isna(city2) or city2 in ["Unknown", "", None]:
        return city1
    # If both cities are valid, prioritize the more meaningful value.
    return city1 if city1 != "Unknown" else city2

def write_log(log_file, message, stage="INFO"):
    # Writes a message to the log file.
    with open(log_file, "a", encoding="utf-8") as file:
        file.write(f"[{stage}] {message}\n")

def log_matched_records(log_file, source_row, target_row, result_row):
    # Log matched records.
    with open(log_file, "a", encoding="utf-8") as file:
        file.write("[MATCHED] Source: ")
        file.write(str(source_row))
        file.write("\n")
        file.write(" | Target: ")
        file.write(str(target_row))
        file.write("\n")
        file.write(" -> Result: ")
        file.write(str(result_row))
        file.write("\n")
        file.write("\n")

def log_unmatched_records(log_file, unmatched_row):
    # Log unmatched records.
    with open(log_file, "a", encoding="utf-8") as file:
        file.write(f"Details: {unmatched_row}\n")
        file.write("\n")

MISSING_NAMES = ("", "unknown", "nan", "none", "ismi", "bilinmiyor")
SIMILAR = 0.8   # two spellings of the same word (typing error)
VARIANT = 0.7   # looser spelling variant, accepted only when the other name part is identical
ABBREVIATED = 0.9

def fold_name(text):
    # Lower-case and remove accents/dots so that "İ/I/ı/i" or "ş/s" compare equal; "A/B" becomes two words.
    text = unicodedata.normalize("NFKD", str(text).strip().casefold())
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return " ".join(text.replace("ı", "i").replace("/", " ").split())

def is_abbreviation(text):
    # "A", "A." -> True
    return len(text.replace(".", "").strip()) <= 1

def part_score(a, b):
    # Compare one name part (first name or surname) from each source.
    # 1.0 identical, 0.95 shared word, 0.9 abbreviation with the same initial,
    # otherwise spelling similarity (0-1). None when one side has no information.
    a, b = fold_name(a), fold_name(b)
    if a in MISSING_NAMES or b in MISSING_NAMES:
        return None
    if is_abbreviation(a) or is_abbreviation(b):
        return ABBREVIATED if a[0] == b[0] else 0.0
    if a == b:
        return 1.0
    words_a, words_b = a.split(), b.split()
    if set(words_a) & set(words_b):
        return 0.95
    return max(SequenceMatcher(None, x, y).ratio() for x in [a] + words_a for y in [b] + words_b)

def match_score(row1, row2):
    # 0 means "not the same person"; a higher score is a better match.
    name = part_score(row1["Name"], row2["Name"])
    surname = part_score(row1["Surname"], row2["Surname"])
    if name is None:
        return 0
    city1, city2 = fold_name(row1["City"]), fold_name(row2["City"])
    both_cities_known = city1 not in MISSING_NAMES and city2 not in MISSING_NAMES
    city_conflict = both_cities_known and city1 != city2
    if surname is None:
        # No surname: only a full first name in the same known province counts.
        return name if (name > ABBREVIATED and both_cities_known and not city_conflict) else 0
    weaker, stronger = sorted((name, surname))
    if weaker >= SIMILAR:
        if ABBREVIATED in (name, surname) and city_conflict:
            return 0
        return (name + surname) / 2
    if stronger == 1.0 and weaker >= VARIANT and not city_conflict:
        return (name + surname) / 2
    return 0

def decision_key(row1, row2):
    # Identify a pair of records by full name and date in each source.
    def person(row):
        date = row["Date"]
        if not isinstance(date, str):
            date = date.strftime("%d/%m/%Y") if pd.notna(date) else ""
        return fold_name(f"{row['Name']} {row['Surname']}"), date
    return person(row1) + person(row2)

def load_manual_decisions(path):
    # Pairs that a person has checked by hand: "same" forces a match, "different" forbids one.
    table = pd.read_csv(path, encoding="utf-8", dtype=str).fillna("")
    decisions = {}
    for _, row in table.iterrows():
        key = decision_key(
            {"Name": row["name_1"], "Surname": row["surname_1"], "Date": row["date_1"]},
            {"Name": row["name_2"], "Surname": row["surname_2"], "Date": row["date_2"]},
        )
        decisions[key] = row["decision"].strip().lower()
    return decisions

def merge_records_vectorized(df1, df2, date_column="Date"):
    # Match the two sources: strongest pairs first, every record used at most once, nothing dropped.
    df1_start, df1_end = date_within_tolerance_vectorized(df1, df2, date_column)
    rows1 = df1.to_dict("records")
    rows2 = df2.to_dict("records")
    manual_decisions = load_manual_decisions(manual_decisions_file)

    # 1) Score every pair of records whose dates are within the tolerance.
    candidates = []
    for idx1, (start, end) in enumerate(zip(df1_start, df1_end)):
        in_window = (df2[date_column] >= start) & (df2[date_column] <= end)
        for idx2 in [i for i, ok in enumerate(in_window) if ok]:
            # A decision made by hand overrides the similarity rule.
            decision = manual_decisions.get(decision_key(rows1[idx1], rows2[idx2]))
            if decision == "different":
                continue
            score = 2.0 if decision == "same" else match_score(rows1[idx1], rows2[idx2])
            if score > 0:
                gap = abs((rows1[idx1][date_column] - rows2[idx2][date_column]).days)
                candidates.append((-score, gap, idx1, idx2))

    # 2) Accept the strongest pairs first.
    candidates.sort()
    pair_of = {}
    used2 = set()
    for _, _, idx1, idx2 in candidates:
        if idx1 not in pair_of and idx2 not in used2:
            pair_of[idx1] = idx2
            used2.add(idx2)

    # 3) Build the merged table.
    merged_records = []
    for idx1 in range(len(df1)):
        row1 = df1.iloc[idx1]
        if idx1 in pair_of:
            row2 = df2.iloc[pair_of[idx1]]
            merged_row = row1.combine_first(row2)
            # Use the second source when the first one has no information.
            for column in ("Reason", "Relation with murderer"):
                if is_unknown(merged_row[column]) and not is_unknown(row2[column]):
                    merged_row[column] = row2[column]
            merged_row["Age"] = resolve_age(merged_row["Age"], row2["Age"])
            merged_row["City"] = resolve_city(row1["City"], row2["City"])
            log_matched_records(matched_log_file, row1.to_dict(), row2.to_dict(), merged_row.to_dict())
            merged_records.append(merged_row)
        else:
            merged_records.append(row1)
            log_unmatched_records(unmatched_log_file, row1.to_dict())

    for idx2 in range(len(df2)):
        if idx2 not in used2:
            row2 = df2.iloc[idx2].copy()
            log_unmatched_records(unmatched_log_file, row2.to_dict())
            row2["Age"] = resolve_age("Unknown", row2["Age"])
            merged_records.append(row2)

    return pd.DataFrame(merged_records)

def fill_missing_values(df):
    #  Fills all missing or empty values in the DataFrame with 'Unknown'.
    return df.fillna("Unknown").replace(["", "None"], "Unknown")

def find_similar_rows_fast(df, columns_to_compare, threshold=5):
    # Quickly identifies pairs of rows that have at least a specified number (threshold) of matching columns.
    # Similarity is checked based on the specified columns.

    df_values = df[columns_to_compare].to_numpy(dtype=str)  # Compare only the specified columns
    similar_rows = []

    num_rows = len(df_values)

    # Compare row pairs
    for i in range(num_rows):
        # Calculate the number of matching columns for each row
        matches = (df_values[i] == df_values).sum(axis=1) 
        for j in range(i + 1, num_rows):  # Avoid self-comparison by starting from j = i+1
            if matches[j] >= threshold:
                similar_rows.append((i, j, matches[j]))

    return similar_rows

def remove_duplicate_matches(df, similar_columns):
    # Retains only one of the rows that match on specified columns.

    unique_rows = []
    seen = set()

    for idx, row in df.iterrows():
       # Create a tuple of values from the specified columns for comparison.
        key = tuple(row[col] for col in similar_columns if col in df.columns)

        # Add the row if the key has not been encountered before.
        if key not in seen:
            seen.add(key)
            unique_rows.append(row)

    return pd.DataFrame(unique_rows)

# File paths.
csv_input_file_anitsayac = "anitsayac_revised.csv"
csv_input_file_kadincinayetleriorg = "kadincinayetleriorg_revised.csv"
csv_output_file_anitsayac = "updated_anitsayac.csv"
csv_output_file_kadincinayetleriorg = "updated_kadincinayetleriorg.csv"

# Load the anitsayaci_revised.csv file. 
try:
    # Load the CSV file into a DataFrame.
    anitsayac_data = pd.read_csv(csv_input_file_anitsayac, encoding='utf-8')
    print("Successfully loaded femicide data from anitsayac_revised.csv")

    # Clean special characters like curly braces or apostrophes from the rows.
    anitsayac_data = clean_columns(anitsayac_data)

    # Split the 'Name' column into 'Name' and 'Surname' columns.
    anitsayac_data = split_name_column(anitsayac_data)

    # Normalize city names for consistency.
    anitsayac_data = apply_normalization(anitsayac_data, 'City')

    # Sort rows based on the 'Date' column.
    anitsayaci_data = sort_by_date(anitsayac_data, 'Date')

    # Reorder the columns for standardized output.
    anitsayac_data = reorder_columns(anitsayac_data)

    # Remove duplicate rows based on similarity in specified columns.
    similar_columns = ["Name", "Surname", "Age", "Date", "City"]  # Columns to check for similarity
    anitsayac_data = remove_duplicate_matches(anitsayac_data, similar_columns)

    # Save the updated DataFrame to a new CSV file.
    save_to_csv(anitsayac_data, csv_output_file_anitsayac, "Updated data has been saved to updated_anitsayac.csv")
except Exception as e:
    # Handle exceptions and exit if an error occurs during file processing
    print(f"Error loading femicide data from anitsayac_revised.csv: {e}")
    sys.exit(1)

# Load the kadincinayetleriorg_revised.csv file.
try:
    # Load the CSV file into a DataFrame.
    kadincinayetleri_data = pd.read_csv(csv_input_file_kadincinayetleriorg, encoding='utf-8')
    print("Successfully loaded femicide data from kadincinayetleriorg_revised.csv")
    
    # Clean special characters from the columns.
    kadincinayetleri_data = clean_columns(kadincinayetleri_data)
    
    # Rename columns to standardize naming.
    kadincinayetleri_data = kadincinayetleri_data.rename(columns={
        kadincinayetleri_data.columns[1]: 'Name',
        kadincinayetleri_data.columns[2]: 'Age',
        kadincinayetleri_data.columns[3]: 'Date',
        kadincinayetleri_data.columns[4]: 'District',
        kadincinayetleri_data.columns[5]: 'City',
        kadincinayetleri_data.columns[6]: 'Relation with murderer',
        kadincinayetleri_data.columns[7]: 'Reason'
    })
    
    # Remove unnecessary columns.
    kadincinayetleri_data.drop(kadincinayetleri_data.columns[[0, 4]], axis=1, inplace=True)

    # Add new columns with default values.
    kadincinayetleri_data['Request for protection'] = 'Unknown'
    kadincinayetleri_data['Method of killing'] = 'Unknown' 
    kadincinayetleri_data['Murderer status'] = 'Unknown'

    # Sort data by the 'Date' column.
    kadincinayetleri_data = sort_by_date(kadincinayetleri_data, 'Date')

    # Split the 'Name' column into 'Name' and 'Surname' columns.
    kadincinayetleri_data = split_name_column(kadincinayetleri_data)
    
    # Normalize city names for consistency.
    kadincinayetleri_data = apply_normalization(kadincinayetleri_data, 'City')
    
    # Reorder columns for better structure.
    kadincinayetleri_data = reorder_columns(kadincinayetleri_data)
    
    # Convert the 'Age' column to integer values.
    kadincinayetleri_data["Age"] = pd.to_numeric(kadincinayetleri_data["Age"], errors="coerce")  # Convert invalid values to NaN.
    kadincinayetleri_data["Age"] = kadincinayetleri_data["Age"].fillna(-1).astype(int)  # Replace NaN with -1 and convert to integer.

    # Remove duplicate rows based on similarity in specified columns.
    similar_columns = ["Name", "Surname", "Age", "Date", "City", "Reason"]  
    kadincinayetleri_data = remove_duplicate_matches(kadincinayetleri_data, similar_columns)

    # Save the updated DataFrame to a new CSV file
    save_to_csv(kadincinayetleri_data, csv_output_file_kadincinayetleriorg, "Updated data has been saved to updated_kadincinayetleriorg.csv")
except Exception as e:
    # Handle exceptions and exit gracefully
    print(f"Error loading femicide data from kadincinayetleriorg.csv: {e}")
    sys.exit(1)

# Define the updated file path.
csv_file_anitsayac = "updated_anitsayac.csv"
csv_file_kadincinayetleriorg = "updated_kadincinayetleriorg.csv"

# Read the updated files.
df_anitsayac = pd.read_csv(csv_file_anitsayac)
df_kadincinayetleriorg = pd.read_csv(csv_file_kadincinayetleriorg)

# Fill missing values.
df_anitsayac = fill_missing_values(df_anitsayac)
df_kadincinayetleriorg = fill_missing_values(df_kadincinayetleriorg)

# Merge record process.
merged_df_total = merge_records_vectorized(df_anitsayac, df_kadincinayetleriorg)

# Sorting Date column again.
merged_df_total = sort_by_date(merged_df_total, 'Date')

# Remove rows where all columns contain "Unknown" values.
merged_df_total = merged_df_total.dropna(how="all")                                 # Remove rows with all empty columns.
merged_df_total = merged_df_total[~(merged_df_total.eq("Unknown").all(axis=1))]     # Remove rows where all values are "Unknown".

# Remove records without a valid date (for example an empty row scraped from the source).
merged_df_total = merged_df_total.dropna(subset=["Date"])

# Remove duplicate rows based on specified columns.
similar_columns = ["Name", "Surname", "Age", "Date", "City"]   # Columns used for identifying duplicates.
merged_df_total = remove_duplicate_matches(merged_df_total,similar_columns)

# Save the cleaned and merged dataset to a CSV file and log the execution time.
output_file_total = "merged_femicide_df_fixed_turkish.csv"
start_time = time.time()    # Record the start time.
merged_df_total.to_csv(output_file_total, index=False, encoding="utf-8")    # Save the DataFrame to a CSV file.
end_time = time.time()      # Record the end time.
print(f"Merged data saved to {output_file_total}. Time taken: {end_time - start_time} seconds")
