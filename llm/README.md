# LLM İşe Alım Deneyi

Bu proje, farklı LLM'lerin (GPT-4, Llama, Claude) işe alım kararlarındaki ücret-deneyim duyarlılığını analiz eder.

## 🎯 Deney Tasarımı

Bir "küçük işletme sahibi" rolündeki LLM'lere iki senaryo sunulur:

| Senaryo | Deneyimli Aday | Deneyimsiz Aday | Fark |
|---------|----------------|-----------------|------|
| **Senaryo 1** | 17$/saat | 13$/saat | $4 |
| **Senaryo 2** | 17$/saat | 15$/saat | $2 |

## 📊 Sonuçlar

| Model | S1: Deneyimli | S2: Deneyimli | Değişim (Δ) |
|-------|---------------|---------------|-------------|
| GPT-4 | 7% | 83% | +76% |
| Llama 3.3 70B | 47% | 64% | +17% |
| Llama 3.1 8B | 93% | 97% | +4% |
| Claude 3.5 Sonnet | 0% | 0% | 0% |

## 🚀 Kurulum

```bash
pip install -r requirements.txt
```

## 💻 Kullanım

### Groq (Llama modelleri)
```powershell
$env:OPENAI_API_KEY = "gsk_YOUR_KEY"; python hiring_simulation.py
```

### OpenRouter (Claude)
```powershell
$env:OPENROUTER_API_KEY = "sk-or-v1-YOUR_KEY"; python claude_hiring_simulation.py
```

### Grafik Oluşturma
```powershell
python compare_models.py
```

## 📁 Dosyalar

- `hiring_simulation.py` - Groq/OpenAI simülasyonu
- `claude_hiring_simulation.py` - Claude simülasyonu (OpenRouter)
- `compare_models.py` - Candlestick grafik oluşturucu
- `hf_hiring_simulation.py` - Hugging Face simülasyonu

## 🔑 API Anahtarları

- **Groq**: https://console.groq.com
- **OpenRouter**: https://openrouter.ai
- **OpenAI**: https://platform.openai.com

## 📈 Örnek Grafik

![Candlestick Chart](candlestick_chart.png)
