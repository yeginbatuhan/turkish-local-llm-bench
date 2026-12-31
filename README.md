# Türkçe Yerel LLM Karnesi · Turkish Local LLM Bench

Hugging Face'te her gün yeni bir model "trend" oluyor. Benim sorum basit: **bu model benim bilgisayarımda, Türkçe iş
yaparken gerçekten işe yarıyor mu?** Bu repo, Ollama ile yerelde çalışan modelleri 6 küçük Türkçe görevde ölçen,
tekrar üretilebilir bir test seti.

**Canlı tablo:** https://unickai.com/lab/turkish-local-llm-bench/ (yedek: https://yeginbatuhan.github.io/turkish-local-llm-bench/)

![Sonuç kartı](docs/card.png)

## Sonuçlar

Donanım: NVIDIA RTX 4070 (12 GB) · 31 GB RAM · Ollama · `temperature 0.2`, en fazla 800 token.

<!-- results:start -->
| # | Model | Puan | Türkçe özet | İlandan JSON çıkarma | Bağlama sadakat (RAG) | Python kodu | Mantık sorusu | Türkçe imla düzeltme | token/sn | VRAM | GPU |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `gemma4:12b` | **58/60** | 8 | 10 | 10 | 10 | 10 | 10 | 116.6 | 8.5 GB | NVIDIA GeForce RTX 4070 |
| 2 | `Eas00000n/RepressedMouse:Q4_K_M` | **48/60** | 8 | 10 | 10 | 2 | 10 | 8 | 57.2 | 8.1 GB | NVIDIA GeForce RTX 4070 |
| 3 | `qwen3:8b` | **47/60** | 9 | 10 | 10 | 4 | 10 | 4 | 77.4 | 5.5 GB | NVIDIA GeForce RTX 4070 |
| 4 | `ISTA-DASLab/Muse-Glimmer-1.5-30B-GSQ-RCO-GGUF:IQ3_S` | **38/60** | 8 | 10 | 10 | 0 | 0 | 10 | 5.5 | 9.5 GB | NVIDIA GeForce RTX 4070 |
| 5 | `inclusionAI/Uni-Merge-Qwen3.5-0.8B-DomainMix-16in1:Q4_K_M` | **27/60** | 8 | 8 | 5 | 0 | 0 | 6 | 436.9 | 1.2 GB | NVIDIA GeForce RTX 4070 |
<!-- results:end -->

## Neden kural tabanlı puanlama?

Birçok küçük benchmark puanı başka bir LLM'e verdiriyor; bu hem pahalı hem de tekrar üretilemez. Burada her görevin
puanı koddan geliyor:

| Görev | Nasıl puanlanıyor |
|---|---|
| Türkçe özet | Tam 2 cümle mi + metindeki 5 ana fikirden kaçı var |
| İlandan JSON çıkarma | JSON geçerli mi, 5 alan beklenen değerle eşleşiyor mu |
| Bağlama sadakat (RAG) | Bağlamdaki cevabı buluyor mu, bağlamda olmayan prim tutarını **uydurmuyor mu** |
| Python kodu | Üretilen `slugify_tr` fonksiyonu ayrı bir süreçte **gerçekten çalıştırılıp** 5 testten geçiriliyor |
| Mantık sorusu | Son satırdaki sayı doğru mu (5 × 3 × 2 = 30) |
| Türkçe imla | 5 tipik hatadan kaçı düzeltildi (yarınki, herkes, anlatacak, ben de, göstereceğim) |

Hız (`token/sn`) Ollama'nın kendi `eval_count / eval_duration` değerinden, VRAM ise model yüklenmeden önce ve sonra
`nvidia-smi` ile ölçülüyor.

## Çalıştırma

```bash
git clone https://github.com/yeginbatuhan/turkish-local-llm-bench
cd turkish-local-llm-bench
uv sync

uv run tllm-bench run gemma4:12b
uv run tllm-bench run hf.co/unsloth/Qwen3-8B-GGUF:Q4_K_M --pull --delete
uv run tllm-bench report
```

`run` sonucu `results/<model>.json` dosyasına yazar, `report` README tablosunu ve `docs/index.html` sayfasını yeniler.
Testler: `uv run --with pytest pytest`.

## Sınırlar

- 6 görev küçük bir set; geniş bir Türkçe benchmark değil, "bu model benim işime yarar mı" sorusuna hızlı bir cevap.
- Tek seferlik ölçüm, düşük sıcaklıkla. Aynı model iki koşu arasında oynayabiliyor: gemma4:12b 58 ↔ 59, düşünmeye
  meyilli Muse-Glimmer 30 ↔ 38 aldı. Sonuçlar farklı kuantizasyon ve donanımda da değişir.
- Kod görevi, modelin yazdığı kodu yerelde çalıştırır (izole modda, 10 sn sınırla).

## English

A small, reproducible benchmark that runs local LLMs through Ollama on six Turkish tasks (summary, JSON extraction,
context faithfulness, Python code, reasoning, spelling). Scoring is fully rule-based: generated code is executed against
unit tests, no LLM-as-judge. Results above were measured on an RTX 4070 (12 GB).

---

Built by **Batuhan Yegin – AI Developer** · [LinkedIn](https://linkedin.com/in/yeginbatuhan) · [GitHub](https://github.com/yeginbatuhan)
