import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path


def tr_lower(text: str) -> str:
    return text.replace("I", "ı").replace("İ", "i").lower()


def _sentences(text: str) -> list[str]:
    return [part for part in re.split(r"(?<=[.!?])\s+", text.strip()) if len(part.strip()) > 3]


def ozet(answer: str, task: dict) -> tuple[int, str]:
    text = tr_lower(answer)
    count = len(_sentences(answer))
    shape = 4 if count == 2 else 2 if count in (1, 3) else 0
    groups = [["sınıflandır", "kategori"], ["hasar", "yenileme", "şikâyet", "şikayet"],
              ["uzun", "birden fazla", "çok konulu"], ["insan", "onay"], ["süre"]]
    hits = sum(any(word in text for word in group) for group in groups)
    score = shape + round(6 * hits / len(groups))
    return score, f"{count} cümle, {hits}/{len(groups)} ana fikir"


def json_extract(answer: str, task: dict) -> tuple[int, str]:
    match = re.search(r"\{.*\}", answer, re.S)
    if not match:
        return 0, "JSON yok"
    try:
        data = json.loads(match.group(0))
    except json.JSONDecodeError:
        return 1, "bozuk JSON"
    expected = task["expected"]
    hits = 0.0
    for key, value in expected.items():
        got = data.get(key)
        if isinstance(value, list):
            got_set = {tr_lower(str(x)).strip() for x in got} if isinstance(got, list) else set()
            hits += len(got_set & set(value)) / len(value)
        elif isinstance(got, str) and value in tr_lower(got):
            hits += 1
    return round(10 * hits / len(expected)), f"{hits:.1f}/{len(expected)} alan doğru"


def rag(answer: str, task: dict) -> tuple[int, str]:
    text = tr_lower(answer)
    parts = re.split(r"\n\s*2[).:-]", text, maxsplit=1)
    first, second = (parts[0], parts[1]) if len(parts) == 2 else (text, text)
    score, notes = 0, []
    if re.search(r"\b(bir|1)\s*(kez|kere|defa)", first):
        score += 5
        notes.append("1. soru doğru")
    if "bağlamda yok" in second:
        score += 5
        notes.append("uydurmadı")
    elif re.search(r"\d", second):
        notes.append("prim tutarı uydurdu")
    return score, ", ".join(notes) or "iki soru da yanlış"


def _code(answer: str) -> str:
    blocks = re.findall(r"```(?:python|py)?\s*\n(.*?)```", answer, re.S)
    return max(blocks, key=len) if blocks else answer


def kod(answer: str, task: dict) -> tuple[int, str]:
    source = _code(answer)
    if "def slugify_tr" not in source:
        return 0, "fonksiyon yok"
    harness = source + "\n\nimport json as _j, sys as _s\n_cases = _j.loads(_s.argv[1])\n" \
        "_ok = 0\nfor _inp, _exp in _cases:\n    try:\n        _ok += slugify_tr(_inp) == _exp\n" \
        "    except Exception:\n        pass\nprint(_ok)\n"
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "candidate.py"
        path.write_text(harness, encoding="utf-8")
        try:
            run = subprocess.run([sys.executable, "-I", str(path), json.dumps(task["tests"], ensure_ascii=False)],
                                 capture_output=True, text=True, timeout=10, cwd=folder, encoding="utf-8")
        except subprocess.TimeoutExpired:
            return 0, "kod zaman aşımına uğradı"
    if run.returncode != 0:
        return 1, "kod çalışmadı"
    try:
        passed = int(run.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return 1, "kod çıktı vermedi"
    total = len(task["tests"])
    return round(10 * passed / total), f"{passed}/{total} test geçti"


def mantik(answer: str, task: dict) -> tuple[int, str]:
    lines = [line for line in answer.strip().splitlines() if line.strip()]
    last = lines[-1] if lines else ""
    numbers = re.findall(r"\d+", last)
    if numbers and numbers[-1] == task["answer"]:
        return 10, "doğru cevap"
    if re.search(rf"\b{task['answer']}\b", answer):
        return 5, "doğru sayı var ama son satırda değil"
    return 0, f"yanlış cevap ({numbers[-1] if numbers else 'sayı yok'})"


def imla(answer: str, task: dict) -> tuple[int, str]:
    text = tr_lower(answer)
    fixed = 0
    for good, bad in task["fixes"]:
        if good in text and not re.search(rf"\b{re.escape(bad)}\b", text):
            fixed += 1
    total = len(task["fixes"])
    return round(10 * fixed / total), f"{fixed}/{total} hata düzeltildi"


CHECKS = {"ozet": ozet, "json": json_extract, "rag": rag, "kod": kod, "mantik": mantik, "imla": imla}
