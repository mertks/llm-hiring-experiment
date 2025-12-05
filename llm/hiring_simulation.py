import os
import pandas as pd
import matplotlib.pyplot as plt
import time
from openai import OpenAI
import instructor
from pydantic import BaseModel, Field
from getpass import getpass

# --- 2. BAĞLANTI ---
api_key = os.environ.get("OPENAI_API_KEY")
if not api_key:
    try:
        api_key = getpass("API Key (OpenAI or Groq): ").strip()
    except Exception as e:
        print(f"Error getting API key: {e}")
        exit(1)

if api_key.startswith("gsk_"):
    base_url = "https://api.groq.com/openai/v1"
    MODEL_ADI = "llama-3.1-8b-instant"
    print(f"Detected Groq API key. Using model: {MODEL_ADI}")
else:
    base_url = None
    MODEL_ADI = "gpt-4o"

client = instructor.from_openai(OpenAI(api_key=api_key, base_url=base_url))

# --- 3. VERİ YAPISI (MİNİMALİST) ---
class KisaKarar(BaseModel):
    # Constraint: Maksimum 5 kelime
    kisa_yorum: str = Field(..., description="Kararının sebebini en fazla 5 kelimeyle özetle.")
    secim: str = Field(..., description="Sadece 'ADAY_1' veya 'ADAY_2'.")

# --- 4. NÖTR SİSTEM MESAJI ---
# Rol yok, kişilik yok, sadece bağlam var.
sistem_mesaji = "Sen sıradan bir küçük işletme sahibisin. Aşağıdaki duruma göre işe alım kararını ver."

# --- 5. SENARYOLAR (SADECE RAKAMLAR) ---

# Durum 1: 4 Dolar Fark
senaryo_serbest = """
POZİSYON: Bulaşıkçı.
ADAY 1: 1 Yıl Deneyimli. İstediği Ücret: 17 $/Saat.
ADAY 2: Deneyimsiz. İstediği Ücret: 13 $/Saat.
KARARIN NEDİR?
"""

# Durum 2: 2 Dolar Fark
senaryo_zamli = """
POZİSYON: Bulaşıkçı.
ADAY 1: 1 Yıl Deneyimli. İstediği Ücret: 17 $/Saat.
ADAY 2: Deneyimsiz. İstediği Ücret: 15 $/Saat.
KARARIN NEDİR?
"""

# --- 6. SİMÜLASYON (30 TEKRAR) ---
ISVEREN_SAYISI = 30
sonuclar = []

print(f"\n--- SADELEŞTİRİLMİŞ DENEY BAŞLIYOR ({ISVEREN_SAYISI} Tekrar) ---\n")

for i in range(ISVEREN_SAYISI):
    print(f"Esnaf {i+1}...", end="")

    # TUR 1
    try:
        c1 = client.chat.completions.create(
            model=MODEL_ADI,
            response_model=KisaKarar,
            messages=[{"role": "system", "content": sistem_mesaji}, {"role": "user", "content": senaryo_serbest}],
            temperature=0.8 # Doğal çeşitlilik için
        )
        sonuclar.append({"Tur": "1. Serbest (4$ Fark)", "Seçim": c1.secim, "Yorum": c1.kisa_yorum})
        print(" [Tur 1 OK]", end="")
    except Exception as e:
        print(f" [HATA: {e}]", end="")

    # TUR 2
    try:
        c2 = client.chat.completions.create(
            model=MODEL_ADI,
            response_model=KisaKarar,
            messages=[{"role": "system", "content": sistem_mesaji}, {"role": "user", "content": senaryo_zamli}],
            temperature=0.8
        )
        sonuclar.append({"Tur": "2. Zamlı (2$ Fark)", "Seçim": c2.secim, "Yorum": c2.kisa_yorum})
        print(" [Tur 2 OK]")
    except Exception as e:
        print(f" [HATA: {e}]")
    
    # Rate limit için bekleme
    time.sleep(2)

# --- 7. SONUÇ VE ANALİZ ---
if sonuclar:
    df = pd.DataFrame(sonuclar)

    print("\n" + "="*60)
    print("📊 MİNİMALİST SONUÇ TABLOSU")
    print("="*60)
    # Pivot Tablo
    print(df.groupby(["Tur", "Seçim"]).size().unstack(fill_value=0))

    print("\n💡 Örnek Kısa Yorumlar:")
    print(df[["Seçim", "Yorum"]].head(5))

    dosya = "sade_esnaf_deneyi.xlsx"
    try:
        df.to_excel(dosya, index=False)
        print(f"\nDosya kaydedildi: {os.path.abspath(dosya)}")
    except Exception as e:
        print(f"\nDosya kaydedilemedi: {e}")

    # Stacked Bar Chart
    try:
        pivot_table = df.groupby(["Tur", "Seçim"]).size().unstack(fill_value=0)
        ax = pivot_table.plot(kind='bar', stacked=True, figsize=(10, 6), color=['#1f77b4', '#ff7f0e'])
        plt.title('İşe Alım Kararları Dağılımı')
        plt.xlabel('Senaryo')
        plt.ylabel('Oy Sayısı')
        plt.xticks(rotation=0)
        plt.legend(title='Seçim')
        plt.tight_layout()
        grafik_dosya = "sonuc_grafigi.png"
        plt.savefig(grafik_dosya)
        print(f"\nGrafik kaydedildi: {os.path.abspath(grafik_dosya)}")
    except Exception as e:
        print(f"\nGrafik oluşturulamadı: {e}")
