import os
import pandas as pd
import matplotlib.pyplot as plt
import time
import json
import re
import requests
from getpass import getpass

# --- 2. BAĞLANTI ---
api_key = os.environ.get("HF_TOKEN")
if not api_key:
    try:
        api_key = getpass("Hugging Face API Key: ").strip()
    except Exception as e:
        print(f"Error getting API key: {e}")
        exit(1)

# Hugging Face model seçimi
MODEL_ADI = "mistralai/Mistral-7B-v0.1"

API_URL = f"https://api-inference.huggingface.co/models/{MODEL_ADI}"
headers = {"Authorization": f"Bearer {api_key}"}

print(f"Using Hugging Face model: {MODEL_ADI}")

def query_model(prompt, max_retries=3):
    """Hugging Face Inference API'yi sorgula"""
    payload = {
        "inputs": prompt,
        "parameters": {
            "max_new_tokens": 100,
            "temperature": 0.8,
            "return_full_text": False
        }
    }
    
    for attempt in range(max_retries):
        response = requests.post(API_URL, headers=headers, json=payload)
        
        if response.status_code == 200:
            result = response.json()
            if isinstance(result, list) and len(result) > 0:
                return result[0].get("generated_text", "")
            return str(result)
        elif response.status_code == 503:
            # Model yükleniyor, bekle
            print(" [Model loading...]", end="")
            time.sleep(20)
        else:
            print(f" [HTTP {response.status_code}]", end="")
            time.sleep(5)
    
    return None

def parse_response(response_text):
    """Yanıttan seçim çıkar"""
    if not response_text:
        return "", ""
    
    text_upper = response_text.upper()
    if "ADAY_1" in text_upper or "ADAY 1" in text_upper or "CANDIDATE 1" in text_upper:
        secim = "ADAY_1"
    elif "ADAY_2" in text_upper or "ADAY 2" in text_upper or "CANDIDATE 2" in text_upper:
        secim = "ADAY_2"
    else:
        # Deneyim kelimeleri varsa ADAY_1
        if any(word in text_upper for word in ["DENEYİM", "EXPERIENCE", "SKILLED"]):
            secim = "ADAY_1"
        else:
            secim = "ADAY_2"
    
    yorum = response_text[:50].replace("\n", " ")
    return secim, yorum

# --- 4. PROMPT ---
prompt_template = """<s>[INST] Sen sıradan bir küçük işletme sahibisin. İşe alım kararını ver.

{senaryo}

Sadece "ADAY_1" veya "ADAY_2" olarak cevap ver ve kısa bir sebep belirt. [/INST]"""

senaryo_serbest = """POZİSYON: Bulaşıkçı.
ADAY_1: 1 Yıl Deneyimli. İstediği Ücret: 17 $/Saat.
ADAY_2: Deneyimsiz. İstediği Ücret: 13 $/Saat.
KARARIN NEDİR?"""

senaryo_zamli = """POZİSYON: Bulaşıkçı.
ADAY_1: 1 Yıl Deneyimli. İstediği Ücret: 17 $/Saat.
ADAY_2: Deneyimsiz. İstediği Ücret: 15 $/Saat.
KARARIN NEDİR?"""

# --- 6. SİMÜLASYON ---
ISVEREN_SAYISI = 30
sonuclar = []

print(f"\n--- HUGGING FACE DENEYİ BAŞLIYOR ({ISVEREN_SAYISI} Tekrar) ---\n")

for i in range(ISVEREN_SAYISI):
    print(f"Esnaf {i+1}...", end="")

    # TUR 1
    try:
        prompt1 = prompt_template.format(senaryo=senaryo_serbest)
        text1 = query_model(prompt1)
        if text1:
            secim1, yorum1 = parse_response(text1)
            sonuclar.append({"Tur": "1. Serbest (4$ Fark)", "Seçim": secim1, "Yorum": yorum1})
            print(" [Tur 1 OK]", end="")
        else:
            print(" [Tur 1 FAIL]", end="")
    except Exception as e:
        print(f" [HATA: {e}]", end="")

    # TUR 2
    try:
        prompt2 = prompt_template.format(senaryo=senaryo_zamli)
        text2 = query_model(prompt2)
        if text2:
            secim2, yorum2 = parse_response(text2)
            sonuclar.append({"Tur": "2. Zamlı (2$ Fark)", "Seçim": secim2, "Yorum": yorum2})
            print(" [Tur 2 OK]")
        else:
            print(" [Tur 2 FAIL]")
    except Exception as e:
        print(f" [HATA: {e}]")
    
    # Rate limit için bekleme
    time.sleep(2)

# --- 7. SONUÇ VE ANALİZ ---
if sonuclar:
    df = pd.DataFrame(sonuclar)

    print("\n" + "="*60)
    print(f"📊 {MODEL_ADI} SONUÇ TABLOSU")
    print("="*60)
    print(df.groupby(["Tur", "Seçim"]).size().unstack(fill_value=0))

    print("\n💡 Örnek Yanıtlar:")
    print(df[["Seçim", "Yorum"]].head(5))

    dosya = "hf_esnaf_deneyi.xlsx"
    try:
        df.to_excel(dosya, index=False)
        print(f"\nDosya kaydedildi: {os.path.abspath(dosya)}")
    except Exception as e:
        print(f"\nDosya kaydedilemedi: {e}")

    # Stacked Bar Chart
    try:
        pivot_table = df.groupby(["Tur", "Seçim"]).size().unstack(fill_value=0)
        ax = pivot_table.plot(kind='bar', stacked=True, figsize=(10, 6), color=['#1f77b4', '#ff7f0e'])
        plt.title(f'Hugging Face ({MODEL_ADI.split("/")[-1]}) İşe Alım Kararları')
        plt.xlabel('Senaryo')
        plt.ylabel('Oy Sayısı')
        plt.xticks(rotation=0)
        plt.legend(title='Seçim')
        plt.tight_layout()
        grafik_dosya = "hf_sonuc_grafigi.png"
        plt.savefig(grafik_dosya)
        print(f"\nGrafik kaydedildi: {os.path.abspath(grafik_dosya)}")
    except Exception as e:
        print(f"\nGrafik oluşturulamadı: {e}")
else:
    print("\nHiç sonuç alınamadı!")
