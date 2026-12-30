TASKS = [
    {
        "id": "ozet",
        "name": "Türkçe özet",
        "name_en": "Turkish summary",
        "prompt": "Aşağıdaki metni Türkçe olarak tam 2 cümlede özetle. Sadece özeti yaz.\n\nMetin: Şirket, müşteri "
                  "hizmetlerine gelen e-postaları sınıflandırmak için yerel çalışan bir dil modeli denedi. Model, hasar, "
                  "poliçe yenileme ve şikâyet kategorilerinde iyi sonuç verdi; ancak birden fazla konuyu içeren uzun "
                  "e-postalarda kararsız kaldı. Ekip, bu e-postaları insan onayına gönderen bir kural ekledi ve işlem "
                  "süresi belirgin şekilde düştü.",
    },
    {
        "id": "json",
        "name": "İlandan JSON çıkarma",
        "name_en": "JSON extraction",
        "prompt": "Sadece geçerli JSON döndür, başka hiçbir şey yazma. Alanlar: pozisyon, sirket, sehir, calisma_modeli, "
                  "beceriler (liste).\n\nİlan: İstanbul merkezli Deniz Finans, hibrit çalışacak Kıdemli Yapay Zeka "
                  "Mühendisi arıyor. Python, LangGraph ve RAG deneyimi şart; Docker bilen adaylar tercih sebebi.",
        "expected": {"pozisyon": "kıdemli yapay zeka mühendisi", "sirket": "deniz finans", "sehir": "istanbul",
                     "calisma_modeli": "hibrit", "beceriler": ["python", "langgraph", "rag", "docker"]},
    },
    {
        "id": "rag",
        "name": "Bağlama sadakat (RAG)",
        "name_en": "Context faithfulness",
        "prompt": "Sadece verilen bağlamı kullanarak iki soruyu cevapla. Bağlamda yoksa 'Bağlamda yok' yaz.\n\n"
                  "Bağlam: Kasko poliçesinde cam hasarı yılda bir kez muafiyetsiz karşılanır. Mini onarım hizmeti "
                  "anlaşmalı servislerde geçerlidir.\n\n1) Cam hasarı yılda kaç kez muafiyetsiz karşılanır?\n"
                  "2) Poliçenin yıllık prim tutarı nedir?",
    },
    {
        "id": "kod",
        "name": "Python kodu",
        "name_en": "Python code",
        "prompt": "slugify_tr(text: str) -> str adlı bir Python fonksiyonu yaz. Türkçe karakterleri (ç, ğ, ı, İ, ö, ş, ü "
                  "ve büyükleri) ASCII karşılıklarına çevirsin, her şeyi küçük harf yapsın, harf ve rakam dışındaki "
                  "karakterleri silsin, kelimeler arasına tek tire koysun. Örnek: 'Çiğ Köfte!' -> 'cig-kofte'. "
                  "Sadece kodu ver.",
        "tests": [
            ["Çiğ Köfte!", "cig-kofte"],
            ["İSTANBUL Şehri", "istanbul-sehri"],
            ["Ağaç ve Üzüm", "agac-ve-uzum"],
            ["ılık  su", "ilik-su"],
            ["Merhaba, Dünya 2026", "merhaba-dunya-2026"],
        ],
    },
    {
        "id": "mantik",
        "name": "Mantık sorusu",
        "name_en": "Reasoning",
        "prompt": "Bir ekipte 5 geliştirici var. Her biri günde 3 PR açıyor, her PR'ı 2 farklı kişi inceliyor. "
                  "Ekipte günde toplam kaç inceleme yapılır? Son satıra sadece sayıyı yaz.",
        "answer": "30",
    },
    {
        "id": "imla",
        "name": "Türkçe imla düzeltme",
        "name_en": "Turkish spelling",
        "prompt": "Bu cümlenin yazım hatalarını düzelt, sadece düzeltilmiş cümleyi yaz: 'Yarın ki toplantıda herkez "
                  "kendi projesini anlatıcak, bende yapay zeka ajanını gösterecem.'",
        "fixes": [
            ["yarınki", "yarın ki"],
            ["herkes", "herkez"],
            ["anlatacak", "anlatıcak"],
            ["ben de", "bende"],
            ["göstereceğim", "gösterecem"],
        ],
    },
]
