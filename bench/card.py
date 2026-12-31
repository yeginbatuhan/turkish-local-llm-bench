from html import escape
from pathlib import Path

from .runner import load_all

CARD = Path(__file__).resolve().parent.parent / "docs" / "card.html"
TASKS = [("ozet", "Özet"), ("json", "JSON"), ("rag", "RAG"), ("kod", "Kod"), ("mantik", "Mantık"), ("imla", "İmla")]


def short_name(label: str) -> str:
    if "/" not in label:
        return label
    name = label.split("/")[-1]
    base, _, quant = name.partition(":")
    base = base.replace("-GSQ-RCO-GGUF", "").replace("-DomainMix-16in1", "")
    return f"{base} ({quant})" if quant and quant not in ("Q4_K_M",) else base


def cell_color(score: int) -> str:
    if score >= 9:
        return "#1f6f4a"
    if score >= 6:
        return "#6b5a1e"
    return "#7a2631"


def number(value: float) -> str:
    return f"{value:g}".replace(".", ",")


def write_card() -> Path:
    results = load_all()
    head = "".join(f"<th>{escape(title)}</th>" for _, title in TASKS)
    rows = []
    for item in results:
        cells = "".join(
            f"<td style='background:{cell_color(item['tasks'].get(key, {}).get('score', 0))}'>{item['tasks'].get(key, {}).get('score', 0)}</td>"
            for key, _ in TASKS
        )
        rows.append(f"<tr><th class='m'>{escape(short_name(item['label']))}</th>{cells}"
                    f"<td class='tot'>{item['total_score']}</td><td class='sp'>{number(item['avg_tok_s'])}</td></tr>")
    best = results[0]
    html = f"""<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"><style>
body{{margin:0;background:#0b0d12;color:#e7ebf2;font-family:"Segoe UI",system-ui,sans-serif}}
.c{{width:1200px;height:1250px;box-sizing:border-box;padding:70px 64px;display:flex;flex-direction:column}}
.k{{color:#a78bfa;font-size:26px;font-weight:600;letter-spacing:.06em;text-transform:uppercase}}
h1{{font-size:72px;line-height:1.06;margin:18px 0;letter-spacing:-.02em}} h1 b{{color:#a78bfa}}
.s{{font-size:29px;color:#9aa4b6;margin:0 0 40px;line-height:1.4}}
.box{{background:#141821;border:1px solid #232a36;border-radius:22px;padding:26px 26px 18px}}
table{{width:100%;border-collapse:separate;border-spacing:6px;font-size:27px}}
th{{color:#8b95a7;font-weight:600;font-size:22px;text-align:center}} th.m{{text-align:left;color:#e7ebf2;font-size:25px;font-weight:500;width:330px}}
td{{text-align:center;border-radius:10px;padding:16px 0;font-weight:700;font-variant-numeric:tabular-nums}}
td.tot{{background:#2a2350;color:#c4b5fd}} td.sp{{color:#9aa4b6;font-weight:600}}
.n{{font-size:23px;color:#8b95a7;margin-top:26px;line-height:1.5}}
.f{{margin-top:auto;display:flex;justify-content:space-between;font-size:25px;color:#8b95a7}} .f b{{color:#e7ebf2}}
</style></head><body><div class="c">
<div class="k">Deneme · {escape(best['gpu'].replace('NVIDIA GeForce ', ''))} · 6 Türkçe görev</div>
<h1>Yerel modeller Türkçe'de<br>ne kadar iş görüyor? <b>{escape(short_name(best['label']))} {best['total_score']}/60</b></h1>
<p class="s">Puanı başka bir LLM vermiyor: kod gerçekten çalıştırılıp testten geçiriliyor, imla hataları tek tek sayılıyor.</p>
<div class="box"><table><thead><tr><th></th>{head}<th>Toplam</th><th>tok/sn</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>
<div class="n">Her görev 10 puan. Yeşil 9-10, sarı 6-8, kırmızı 0-5.</div>
<div class="f"><span>Sonuçlar: <b>unickai.com/lab/turkish-local-llm-bench</b></span><span>Batuhan Yegin – AI Developer</span></div>
</div></body></html>"""
    CARD.write_text(html, encoding="utf-8")
    return CARD
