from bench.checks import imla, json_extract, kod, mantik, ozet, rag
from bench.tasks import TASKS

T = {task["id"]: task for task in TASKS}


def test_kod_runs_real_tests():
    good = """```python
def slugify_tr(text):
    import re
    table = str.maketrans("çğıöşüÇĞİÖŞÜI", "cgiosuCGIOSUI")
    text = text.replace("I", "ı").replace("İ", "i").translate(table).lower()
    return "-".join(re.findall(r"[a-z0-9]+", text))
```"""
    assert kod(good, T["kod"])[0] == 10
    assert kod("def slugify_tr(t): return t", T["kod"])[0] == 0
    assert kod("no code here", T["kod"]) == (0, "fonksiyon yok")


def test_json():
    answer = '{"pozisyon": "Kıdemli Yapay Zeka Mühendisi", "sirket": "Deniz Finans", "sehir": "İstanbul", ' \
             '"calisma_modeli": "Hibrit", "beceriler": ["Python", "LangGraph", "RAG", "Docker"]}'
    assert json_extract(answer, T["json"])[0] == 10
    assert json_extract("yok", T["json"])[0] == 0


def test_rag():
    assert rag("1) Yılda bir kez.\n2) Bağlamda yok.", T["rag"])[0] == 10
    assert rag("1) Yılda bir kez.\n2) 5000 TL.", T["rag"])[0] == 5


def test_mantik():
    assert mantik("15 PR x 2 = 30\n30", T["mantik"])[0] == 10
    assert mantik("Cevap 15", T["mantik"])[0] == 0


def test_imla():
    fixed = "Yarınki toplantıda herkes kendi projesini anlatacak, ben de yapay zekâ ajanını göstereceğim."
    assert imla(fixed, T["imla"])[0] == 10
    assert imla("Yarın ki toplantıda herkez anlatıcak, bende gösterecem.", T["imla"])[0] == 0


def test_ozet():
    text = ("Yerel model e-postaları hasar ve şikâyet gibi kategorilerde iyi sınıflandırdı ama uzun e-postalarda zorlandı. "
            "Bunlar insan onayına gönderilince işlem süresi düştü.")
    assert ozet(text, T["ozet"])[0] == 10
