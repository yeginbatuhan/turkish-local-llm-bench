import re
from html import escape
from pathlib import Path

from .runner import load_all
from .tasks import TASKS

ROOT = Path(__file__).resolve().parent.parent
START, END = "<!-- results:start -->", "<!-- results:end -->"


def _num(value, suffix: str = "") -> str:
    return "–" if value in (None, "") else f"{value}{suffix}"


def markdown(rows: list[dict]) -> str:
    head = "| # | Model | Puan | " + " | ".join(task["name"] for task in TASKS) + " | token/sn | VRAM | GPU |"
    line = "|" + "---|" * (len(TASKS) + 6)
    body = []
    for index, row in enumerate(rows, 1):
        cells = " | ".join(str(row["tasks"].get(task["id"], {}).get("score", "–")) for task in TASKS)
        body.append(f"| {index} | `{row['label']}` | **{row['total_score']}/{row['max_score']}** | {cells} | "
                    f"{row['avg_tok_s']} | {_num(row.get('vram_gb'), ' GB')} | {_num(row.get('gpu'))} |")
    return "\n".join([head, line, *body])


def update_readme(rows: list[dict]) -> None:
    path = ROOT / "README.md"
    text = path.read_text(encoding="utf-8")
    block = f"{START}\n{markdown(rows)}\n{END}"
    text = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _: block, text, flags=re.S)
    path.write_text(text, encoding="utf-8")


def _cell(score: int) -> str:
    tone = "good" if score >= 8 else "mid" if score >= 5 else "bad"
    return f"<td class='{tone}'>{score}</td>"


def html(rows: list[dict]) -> str:
    head = "".join(f"<th>{escape(task['name'])}</th>" for task in TASKS)
    body, details = [], []
    for index, row in enumerate(rows, 1):
        cells = "".join(_cell(row["tasks"].get(task["id"], {}).get("score", 0)) for task in TASKS)
        link = f"<a href='{escape(row['source'])}'>{escape(row['label'])}</a>" if row.get("source") else escape(row["label"])
        body.append(f"<tr><td>{index}</td><td class='model'>{link}</td><td><b>{row['total_score']}</b>/{row['max_score']}</td>"
                    f"{cells}<td>{row['avg_tok_s']}</td><td>{_num(row.get('vram_gb'), ' GB')}</td><td>{escape(row['date'])}</td></tr>")
        answers = "".join(
            f"<h4>{escape(task['name'])} · {row['tasks'][task['id']]['score']}/10 · "
            f"{escape(row['tasks'][task['id']]['note'])}</h4><pre>{escape(row['tasks'][task['id']]['answer'])}</pre>"
            for task in TASKS if task["id"] in row["tasks"]
        )
        details.append(f"<details><summary>{escape(row['label'])} cevapları</summary>{answers}</details>")
    gpus = sorted({row["gpu"] for row in rows if row.get("gpu")})
    return f"""<!DOCTYPE html>
<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Türkçe Yerel LLM Karnesi</title>
<style>
body{{font-family:system-ui,-apple-system,Segoe UI,sans-serif;max-width:1100px;margin:2rem auto;padding:0 1rem;color:#1f2328;line-height:1.5}}
h1{{margin-bottom:.2rem}} .muted{{color:#656d76}} table{{border-collapse:collapse;width:100%;margin:1rem 0;font-size:.92rem}}
th,td{{border-bottom:1px solid #d0d7de;padding:.45rem .5rem;text-align:center}} th{{background:#f6f8fa}}
td.model{{text-align:left;font-family:ui-monospace,monospace;font-size:.85rem}} .good{{color:#1a7f37;font-weight:600}}
.mid{{color:#9a6700;font-weight:600}} .bad{{color:#cf222e;font-weight:600}} pre{{white-space:pre-wrap;background:#f6f8fa;padding:.6rem;border-radius:6px}}
details{{margin:.4rem 0}} summary{{cursor:pointer;font-weight:600}} .wrap{{overflow-x:auto}}
</style></head><body>
<h1>Türkçe Yerel LLM Karnesi</h1>
<p class="muted">Ollama ile yerelde çalışan modellerin 6 küçük Türkçe görevdeki sonuçları. Puanlama tamamen kural tabanlı:
kod gerçekten çalıştırılıp test ediliyor, başka bir LLM hakemlik yapmıyor. Donanım: {escape(', '.join(gpus) or '–')}.</p>
<div class="wrap"><table><tr><th>#</th><th>Model</th><th>Puan</th>{head}<th>token/sn</th><th>VRAM</th><th>Tarih</th></tr>
{''.join(body)}</table></div>
<h2>Modellerin cevapları</h2>
{''.join(details)}
<p class="muted">Kod ve görevler: <a href="https://github.com/yeginbatuhan/turkish-local-llm-bench">github.com/yeginbatuhan/turkish-local-llm-bench</a>
· Batuhan Yegin – AI Developer</p>
</body></html>
"""


def build() -> int:
    rows = load_all()
    update_readme(rows)
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "index.html").write_text(html(rows), encoding="utf-8")
    return len(rows)
