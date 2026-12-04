import fitz  # pymupdf
import re
import pandas as pd
import unicodedata

pdf_file = "direktori gapei.pdf"


# ==========================
# 1. Extract text PDF
# ==========================

doc = fitz.open(pdf_file)

all_text = ""

for page in doc:
    lines = page.get_text().splitlines()

    clean_lines = []

    skip_footer = False

    for line in lines:

        line_strip = line.strip()

        # hapus nomor halaman sendiri
        if re.match(r"^\d+$", line_strip):
            continue

        # hapus header/footer
        if "G A B U N G A N" in line_strip:
            skip_footer = True
            continue

        if "I N D O N E S I A N" in line_strip:
            continue

        if "PROFILE & DIREKTORI GABUNGAN PERUSAHAAN EKSPOR INDONESIA" in line_strip:
            skip_footer = False
            continue

        clean_lines.append(line)

    all_text += "\n".join(clean_lines)
    all_text += "\n"

    # text = page.get_text()

    # # ==========================
    # # Hapus header/footer halaman
    # # ==========================

    # # if "G A B U N G A N P E R U S A H A A N" in text:
    # #     print("ketemu gan!!!!!")

    # #     # ambil mulai setelah PROFILE & DIREKTORI
    # #     idx = text.find("PROFILE & DIREKTORI GABUNGAN PERUSAHAAN EKSPOR INDONESIA")

    # #     if idx != -1:

    # #         text = text[
    # #             idx + len("PROFILE & DIREKTORI GABUNGAN PERUSAHAAN EKSPOR INDONESIA") :
    # #         ]

    # marker = "PROFILE & DIREKTORI GABUNGAN PERUSAHAAN EKSPOR INDONESIA"

    # if marker in text:

    #     posisi = text.find(marker)

    #     # ambil setelah judul footer/header
    #     text = text[posisi + len(marker) :]

    # all_text += "\n" + text


# ==========================
# 2. Cleaning text
# ==========================

text = all_text

# ==========================
# Hapus judul provinsi
# ==========================

lines = text.split("\n")

clean_lines = []

for line in lines:

    val = line.strip()

    if len(val) > 3 and val.isupper() and not re.search(r"\d", val) and not "," in val:
        continue

    clean_lines.append(line)


text = "\n".join(clean_lines)

# hapus karakter aneh OCR
# text = text.replace("￾", "")
text = re.sub(r"[^\x09\x0A\x0D\x20-\x7E\u00A0-\uFFFF]", "", text)
text = text.replace("\n\n", "\n")

# 2. gabungkan nomor perusahaan 1-9
# text = re.sub(r"(?m)^(\d{1,2})\.\s*\n+(?=[A-Z])", r"\1. ", text)
text = re.sub(r"(?m)^(\d{1,3})\.\s*\n+\s*", r"\1. ", text)

# # 3. perbaiki URL pecah
# text = re.sub(r"(www\.[A-Za-z0-9\-]+)\s*\n\s*(\d+\.[A-Za-z]+)", r"\1\2", text)

# rapikan spasi
text = re.sub(r"[ \t]+", " ", text)
# print(repr(text[:5000]))
# print(text[:5000])
# text = re.sub(
#     r"(?m)^(\d{1,2})\s*\n+\s*",
#     r"\1.",
#     text
# )

# text = re.sub(r"(?m)^(\d{1,2})\.\s*\n+", r"\1. ", text)
print(text)


# chars = set(text)

# for c in chars:
#     if ord(c) > 127:
#         print(c, hex(ord(c)))

# ==========================
# 3. Split perusahaan
# ==========================

# pattern = r"(?=\d+\.\s)"
# pattern = r"(?=\d+\.)"

# # tangkap nomor perusahaan di awal baris
# pattern = r"(?=\n?\d+\.\s*)"

# records = re.split(pattern, text)

pattern = r"(?=\n[^\n]+,\s*(PT|UD|CV)\b)"  # 1636 pelaku usaha
# pattern = r"(?=\n.*?,\s*(PT|UD|CV)\b)"
# pattern = r"(?=\n?\d*\.*\s*[^\n]+,\s*(PT|UD|CV)\b)"
# pattern = r"(?=\d+\..*?,\s*(PT|UD|CV)\b)"

records = re.split(pattern, text, flags=re.I)

print("Jumlah record:", len(records))

for r in records[:5]:
    print("================")
    print(r[:100])

data = []


# ==========================
# 4. Parsing setiap perusahaan
# ==========================

for item in records:

    item = item.strip()

    if not re.match(r"\d+\.", item):
        continue

    nomor = re.search(r"^(\d+)\.", item)

    if nomor:
        nomor = nomor.group(1)
    else:
        nomor = None

    # Nama perusahaan
    nama = re.search(r"^\d+\.\s*(.*?)\n", item)

    nama = nama.group(1).strip() if nama else None

    # Email
    email = re.search(r"e-Mail\s*:\s*(.*)", item, re.I)

    email = email.group(1).strip() if email else None

    # Website
    website = re.search(r"Website\s*:\s*(.*)", item, re.I)

    website = website.group(1).strip() if website else None

    # Telp
    telp = re.search(r"Telp\.?\s*:\s*(.*)", item, re.I)

    telp = telp.group(1).strip() if telp else None

    # Product
    product = re.search(r"Product.?s\s*:\s*(.*?)(?=\nKomodi)", item, re.I | re.S)

    product = product.group(1).replace("\n", " ").strip() if product else None

    # Komoditi ekspor
    komoditi = re.search(r"Komodi.? Ekspor\s*:\s*(.*)", item, re.I | re.S)

    komoditi = komoditi.group(1).replace("\n", " ").strip() if komoditi else None

    # alamat
    alamat = item

    alamat = re.sub(r"^\d+\..*?\n", "", alamat)

    alamat = re.split(r"(Telp|e-Mail|Website|Product|Komodi)", alamat, flags=re.I)[0]

    alamat = alamat.replace("\n", " ").strip()

    # alamat = re.sub(r"^\d+\.\s*.*?\n", "", item, count=1)

    # alamat = re.split(r"\n(Telp|e-Mail|Website|Product|Komodi)", alamat, flags=re.I)[0]

    # # gabungkan line alamat
    # alamat = alamat.replace("\n", " ").replace("  ", " ").strip()

    data.append(
        {
            "No": nomor,
            "Nama Perusahaan": nama,
            "Alamat": alamat,
            "Telp": telp,
            "Email": email,
            "Website": website,
            "Product": product,
            "Komoditi Ekspor": komoditi,
        }
    )


def fix_ocr_text(value):

    if value is None:
        return None

    value = re.sub(r"\ba[oŌ0]er\b", "after", value, flags=re.IGNORECASE)

    replacements = {
        "Ɵ": "ti",
        "ƫ": "ti",
        "ƞ": "n",
        "Ʃ": "S",
        "ﬁ": "fi",
        "ﬂ": "fl",
        "ﬀ": "ff",
        "ﬃ": "ffi",
        "ﬄ": "ffl",
        "Ō": "O",
        "Ņ": "N",
        "ł": "l",
        "ĩ": "i",
        "’": "' ",
        "–": "-",
        "÷": "/",
        "￾": "",
        "�": "",
    }

    for k, v in replacements.items():
        value = value.replace(k, v)

    value = unicodedata.normalize("NFKC", value)

    return value


# ==========================
# 5. Export
# ==========================

df = pd.DataFrame(data)

df = df.applymap(fix_ocr_text)

df.to_excel("hasil_ekstraksi_gpei.xlsx", index=False)


df.to_csv("hasil_ekstraksi_gpei.csv", index=False, encoding="utf-8")


print(df.head())

print(f"Selesai. Total data: {len(df)} perusahaan")
