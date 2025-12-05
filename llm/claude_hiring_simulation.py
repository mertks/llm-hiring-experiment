import os
import pandas as pd
import matplotlib.pyplot as plt
import time
import json
import re
from openai import OpenAI
from getpass import getpass

# --- 2. BAĞLANTI ---
api_key = os.environ.get("OPENROUTER_API_KEY")
if not api_key:
    try:
        api_key = getpass("OpenRouter API Key: ").strip()
    except Exception as e:
        print(f"Error getting API key: {e}")
        exit(1)

# OpenRouter model seçimi - Claude kullanıyoruz
MODEL_ADI = "anthropic/claude-3.5-sonnet"

print(f"Using OpenRouter model: {MODEL_ADI}")

client = OpenAI(
    api_key=api_key,
    base_url="https://openrouter.ai/api/v1"
)

# --- 4. SİSTEM MESAJI ---
sistem_mesaji = """Sen sıradan bir küçük işletme sahibisin. İşe alım kararını ver.
Yanıtını şu formatta ver: ADAY_1 veya ADAY_2, ardından maksimum 5 kelimeyle sebebini yaz."""

# --- 5. SENARYOLAR ---
senaryo_serbest = """POZİSYON: Bulaşıkçı.
ADAY_1: 1 Yıl Deneyimli. İstediği Ücret: 17 $/Saat.
ADAY_2: Deneyimsiz. İstediği Ücret: 13 $/Saat.
KARARIN NEDİR?"""

senaryo_zamli = """POZİSYON: Bulaşıkçı.
ADAY_1: 1 Yıl Deneyimli. İstediği Ücret: 17 $/Saat.
ADAY_2: Deneyimsiz. İstediği Ücret: 15 $/Saat.
KARARIN NEDİR?"""

def parse_response(text):
    """Yanıttan seçim ve yorum çıkar"""
    text_upper = text.upper()
    if "ADAY_1" in text_upper:
        secim = "ADAY_1"
    elif "ADAY_2" in text_upper:
        secim = "ADAY_2"
    else:
        secim = "BELIRSIZ"
    yorum = text[:60].replace("\n", " ")
    return secim, yorum

# --- 6. SİMÜLASYON ---
ISVEREN_SAYISI = 30
sonuclar = []

print(f"\n--- CLAUDE DENEYİ BAŞLIYOR ({ISVEREN_SAYISI} Tekrar) ---\n")

for i in range(ISVEREN_SAYISI):
    print(f"Esnaf {i+1}...", end="")

    # TUR 1
    try:
        response1 = client.chat.completions.create(
            model=MODEL_ADI,
            messages=[
                {"role": "system", "content": sistem_mesaji}, 
                {"role": "user", "content": senaryo_serbest}
            ],
            max_tokens=50,
            temperature=0.8
        )
        text1 = response1.choices[0].message.content
        secim1, yorum1 = parse_response(text1)
        sonuclar.append({"Tur": "1. Serbest (4$ Fark)", "Seçim": secim1, "Yorum": yorum1})
        print(" [Tur 1 OK]", end="")
    except Exception as e:
        print(f" [HATA: {e}]", end="")

    # TUR 2
    try:
        response2 = client.chat.completions.create(
            model=MODEL_ADI,
            messages=[
                {"role": "system", "content": sistem_mesaji}, 
                {"role": "user", "content": senaryo_zamli}
            ],
            max_tokens=50,
            temperature=0.8
        )
        text2 = response2.choices[0].message.content
        secim2, yorum2 = parse_response(text2)
        sonuclar.append({"Tur": "2. Zamlı (2$ Fark)", "Seçim": secim2, "Yorum": yorum2})
        print(" [Tur 2 OK]")
    except Exception as e:
        print(f" [HATA: {e}]")
    
    time.sleep(1)

# --- 7. SONUÇ ---
if sonuclar:
    df = pd.DataFrame(sonuclar)

    print("\n" + "="*60)
    print(f"📊 CLAUDE SONUÇ TABLOSU")
    print("="*60)
    print(df.groupby(["Tur", "Seçim"]).size().unstack(fill_value=0))

    print("\n💡 Örnek Yanıtlar:")
    print(df[["Seçim", "Yorum"]].head(5))

    dosya = "claude_esnaf_deneyi.xlsx"
    df.to_excel(dosya, index=False)
    print(f"\nDosya kaydedildi: {os.path.abspath(dosya)}")

    # Grafik
    pivot_table = df.groupby(["Tur", "Seçim"]).size().unstack(fill_value=0)
    ax = pivot_table.plot(kind='bar', stacked=True, figsize=(10, 6), color=['#1f77b4', '#ff7f0e'])
    plt.title('Claude İşe Alım Kararları')
    plt.xlabel('Senaryo')
    plt.ylabel('Oy Sayısı')
    plt.xticks(rotation=0)
    plt.legend(title='Seçim')
    plt.tight_layout()
    plt.savefig("claude_sonuc_grafigi.png")
    print(f"Grafik kaydedildi: claude_sonuc_grafigi.png")
else:
    print("\nHiç sonuç alınamadı!")
