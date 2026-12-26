"""Independent source checks and a repeatable, non-identifying audit report."""
from collections import Counter, defaultdict
from datetime import datetime, timedelta
import csv
import json
import re
import sys
from itertools import combinations
from prepare_web_data import (ROOT, SOURCE, DATA, rows, build, age_group, protection,
                              key, safe, BINS, read_map)


def validate():
    if not __debug__:
        raise RuntimeError("Testleri -O olmadan çalıştırın.")
    expected = build()
    for stem, obj in expected.items():
        assert json.loads((DATA / (stem+".json")).read_text("utf8")) == obj, stem
    stats, cities = expected["statistics"], expected["city-statistics"]
    years, national = stats["years"], cities["TR"]
    names = read_map()[0]
    assert set(cities) == set(names.values()) | {"TR"}
    assert [age_group(str(a)) for a in [-1, 0, 17, 18, 25, 26, 35, 36, 45, 46, 55, 56]] == [
        7, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5]
    assert age_group("Reşit Değil") == 0 and age_group("Reşit") == 6
    assert all(key(t) == "izmir" for t in ["İzmi̇r", "Izmır", "İZMİR", "izmir"])
    assert all(protection(s) == 2 for s in ("", "Unknown", "Bilinmiyor", "Tespit Edilemeyen"))
    original = list(rows(SOURCE))
    translated = list(rows("merged_translated_femicide_df.csv"))
    annual, counts, normalized, ages = Counter(), Counter(), Counter(), Counter()
    groups = defaultdict(list)
    missing = 0
    for row in original:
        day = datetime.strptime(row["Date"], "%d/%m/%Y")
        year = day.year
        city = names.get(key(row["City"]))
        if city and city != row["City"]:
            normalized[city] += 1
        annual[year] += 1
        counts[year, city] += 1
        ages[row["Age"]] += 1
        if not city:
            missing += 1
        name, surname = key(row["Name"]), key(row["Surname"])
        if city and min(len(name), len(surname)) >= 3 and "unknown" not in (name, surname):
            groups[name, surname, city].append(day)
    near = sum(abs(a-b) <= timedelta(days=2) for days in groups.values()
               for a, b in combinations(days, 2))
    duplicates = len(original)-len(set(tuple(r.values()) for r in original))
    dup5 = len(original)-len(set(tuple(r[k] for k in ("Name","Surname","Age","City","Date"))
                                 for r in original))
    assert len(original) == sum(national["counts"])
    raw = {}
    with (ROOT / "tuik_population_data_2008-2023.csv").open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.reader(stream, delimiter=";"):
            if len(row) >= 4 and row[2] == "Toplam-Total" and row[1]:
                c = "TR" if row[1] == "Toplam-Total" else names[key(row[1])]
                raw[int(row[0]), c] = int(re.sub(r"\s", "", row[3]))
    for i, year in enumerate(years):
        assert national["counts"][i] == annual[year]
        assert stats["unknown"][i] == counts[year, None]
        assert sum(c["counts"][i] for c in cities.values())+counts[year, None] == 2*annual[year]
        for city, item in cities.items():
            if city != "TR":
                assert counts[year, city] == item["counts"][i]
            assert raw.get((year, city)) == item["population"][i], (year, city)
            if "adult" in item:
                assert min(item["adult"]) >= 5 and sum(item["adult"]) == sum(item["counts"]) >= 100
    for k, demo in stats["categories"].items():
        assert len(demo["total"]) == BINS[k] and sum(demo["total"]) == len(original)
        rest = demo["total"].copy()
        for i, v in enumerate(demo["annual"]):
            if v is not None:
                assert safe(v) and sum(v) == annual[years[i]]
                rest = [a-b for a, b in zip(rest, v)]
        assert safe(rest)
    assert sum(stats["ageCounts"]) == sum(n for a,n in ages.items() if a.isdecimal() and int(a) <= 120)
    assert safe(stats["ageCounts"])
    for group in range(1, 6):
        assert sum(v for a,v in zip(stats["ageStarts"], stats["ageCounts"]) if age_group(str(a)) == group) == stats["categories"]["age"]["total"][group]
    old = Counter()
    for row in rows("femicide_count_by_city_all_years.csv"):
        old[int(row["Year"]), names.get(key(row["City"]))] += int(row["Femicide Count"])
    old_years = {y for y, _ in old}
    diff = sum(old[k] != counts[k] for k in set(old)|set(counts) if k[0] in old_years)
    aligned = len(original) == len(translated) and all(
        a["Date"] == b["Date"] and a["City"] == b["City"] for a, b in zip(original, translated))
    false_no = sum(protection(a["Request for protection"]) == 2 and b["Request for protection"] == "No"
                   for a,b in zip(original, translated)) if aligned else "satır sırası farklı"
    log = (ROOT / "log_matched.txt").read_text("utf8")
    conflicts = Counter()
    pairs = re.findall(r"\[MATCHED\] Source: (.+)\n \| Target: (.+)", log)
    for left, right in pairs:
        for field in ["City","Age","Date"]:
            def field_value(line):
                m = re.search(re.escape("'"+field+"': ")+r"(?:Timestamp\()?'?([^',)]+)", line)
                return key(m[1]) if m else ""
            a, b = field_value(left), field_value(right)
            if a != b and a and b and "unknown" not in (a,b):
                if field != "Age" or (a.isdecimal() and b.isdecimal()):
                    conflicts[field] += 1
    avg = f"{len(original)/len(years):.2f}".replace(".", ",")
    report = [
        "# Veri doğrulama raporu", "",
        f"Kaynak \x60{SOURCE}\x60. {len(original)} kayıt, {len(years)} yıl, {len(names)} il. "
        f"Haritada {len(original)-missing}, il bilgisi eksik {missing}. "
        f"Yıllık ortalama {avg}.",
        "", "## Kaynaklar arası kontroller", "",
        f"- Birleşik tabloda eksik veya bozuk tarih yok. Noktalı harf normalizasyonuyla eşleşen satırlar {dict(normalized)}. Eşleşmeyen bilinen il yok.",
        f"- Birebir yinelenen fazla satır {duplicates}. Ad, soyad, yaş, il ve tarih anahtarında tekrar {dup5}. "
        f"Aynı normalleştirilmiş ad ve soyad (her biri en az üç karakter), aynı bilinen il ve en çok iki gün farkla {near} aday çift. Bu tarama kesin kimlik tespiti sağlamaz. Satır silinmedi.",
        f"- Özgün eşleştirme günlüğünde {len(pairs)} kaynak çifti var. İki dolu il alanı farklı olan {conflicts['City']}, iki sayısal yaş farklı olan {conflicts['Age']}, tarihleri farklı olan {conflicts['Date']} çift var. Farklılıklar tek başına hatalı eşleşme kanıtı değildir.",
        f"- Eski il tablosu {min(old_years)}–{max(old_years)} döneminde. Normalleştirme sonrası bu yıllarda farklı il-yıl hücresi sayısı {diff}.",
        f"- İngilizce CSV ile tarih ve il sıralaması {'uyumlu' if aligned else 'uyumsuz'}. İngilizce No iken açık Yok olmayan kayıt sayısı {false_no}.",
        f"- Geçersiz −1 yaş sayısı {ages['-1']}. Sayısal sıfır geçerli yaş kabul edildi. Yaş bilgisi belirsiz {stats['categories']['age']['total'][-1]}.",
        f"- TÜİK ham CSV ile temiz serinin ortak analiz dönemindeki tüm nüfusları karşılaştırıldı. {len(raw)} il/ülke-yıl girdisi. Her yıl il toplamı ülke nüfusuyla eşit.",
        "", "## Yıllık denge", "", "| Yıl | Türkiye | Haritada | İl bilinmiyor | Toplam nüfus |",
        "|---|---:|---:|---:|---:|",
        *[f"| {y} | {annual[y]} | {annual[y]-counts[y,None]} | {counts[y,None]} | {raw.get((y,'TR'),'—')} |" for y in years],
        "", "## Açıklama denetimi", "",
        "Her dağılımın yayımlanan satırlarında ve yıllar genelinden çıkarılarak bulunabilen kalanında 1–4 arası hücre yok. "
        "İl yaş grubu için en az 100 kayıt ve her grupta en az 5 kayıt arandı. İl-yıl sayıları, başka olay niteliği olmadan yayımlanır.",
        "", "| Dağılım | Saklanan yıl sayısı | Tüm dönem grup toplamları (arayüz sırası) |", "|---|---:|---|",
        *[f"| {k} | {d['annual'].count(None)} | {', '.join(map(str,d['total']))} |" for k,d in stats['categories'].items()]]
    return "\n".join(report)+"\n"


if __name__ == "__main__":
    result = validate()
    if "--report" in sys.argv:
        (ROOT/"reports"/"VALIDATION.md").write_text(result, encoding="utf8")
    print(result)
