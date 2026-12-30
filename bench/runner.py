import json
import re
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

import httpx

from .checks import CHECKS
from .tasks import TASKS

RESULTS = Path(__file__).resolve().parent.parent / "results"
MAX_TOKENS = 800


class Ollama:
    def __init__(self, url: str, timeout: float = 600):
        self.client = httpx.Client(base_url=url, timeout=httpx.Timeout(timeout, connect=10))
        self.timeout = timeout

    def chat(self, model: str, prompt: str) -> dict:
        body = {"model": model, "messages": [{"role": "user", "content": prompt}], "stream": False, "think": False,
                "options": {"temperature": 0.2, "num_ctx": 4096, "num_predict": MAX_TOKENS}, "keep_alive": "10m"}
        response = self.client.post("/api/chat", json=body)
        if response.status_code == 400 and "think" in response.text.lower():
            body.pop("think")
            response = self.client.post("/api/chat", json=body)
        response.raise_for_status()
        return response.json()

    def pull(self, model: str) -> None:
        response = self.client.post("/api/pull", json={"model": model, "stream": False}, timeout=7200)
        if response.status_code != 200:
            raise RuntimeError(response.text[:300])

    def delete(self, model: str) -> None:
        self.client.request("DELETE", "/api/delete", json={"model": model}, timeout=60)

    def loaded(self) -> list[dict]:
        return self.client.get("/api/ps", timeout=10).json().get("models", [])

    def unload_all(self) -> None:
        for row in self.loaded():
            self.client.post("/api/generate", json={"model": row["name"], "keep_alive": 0}, timeout=60)
        for _ in range(60):
            if not self.loaded():
                break
            time.sleep(1)
        time.sleep(5)


def _nvidia(query: str) -> str | None:
    try:
        out = subprocess.run(["nvidia-smi", f"--query-gpu={query}", "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, timeout=15).stdout
        return out.strip().splitlines()[0].strip()
    except Exception:
        return None


def gpu_used_gb() -> float | None:
    value = _nvidia("memory.used")
    return round(int(value) / 1024, 1) if value else None


def gpu_name() -> str | None:
    return _nvidia("name")


def strip_think(text: str) -> str:
    return re.sub(r"<think>.*?</think>", "", text or "", flags=re.S).strip()


def slug(model: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", model.lower().removeprefix("hf.co/")).strip("-")


def default_source(model: str) -> str | None:
    if model.startswith("hf.co/"):
        return "https://huggingface.co/" + model.removeprefix("hf.co/").split(":")[0]
    if "/" not in model:
        return "https://ollama.com/library/" + model.split(":")[0]
    return None


def evaluate(ollama: Ollama, model: str, label: str | None = None, source: str | None = None) -> dict:
    source = source or default_source(model)
    ollama.unload_all()
    before = gpu_used_gb()
    warm = ollama.chat(model, "Merhaba, tek kelimeyle cevap ver.")
    peak = gpu_used_gb()
    gpu_percent = None
    for row in ollama.loaded():
        if model in (row.get("name"), row.get("model")) and row.get("size"):
            gpu_percent = round(100 * row.get("size_vram", 0) / row["size"])
    tasks = {}
    for task in TASKS:
        started = time.monotonic()
        data = ollama.chat(model, task["prompt"])
        message = data.get("message", {})
        answer = strip_think(message.get("content", ""))
        tokens, duration = data.get("eval_count", 0), data.get("eval_duration", 0)
        sample = gpu_used_gb()
        if sample is not None and (peak is None or sample > peak):
            peak = sample
        if answer:
            score, note = CHECKS[task["id"]](answer, task)
        else:
            thought = bool(message.get("thinking")) or "<think>" in message.get("content", "")
            score, note = 0, f"boş cevap ({MAX_TOKENS} token düşünmeye gitti)" if thought else "boş cevap"
        tasks[task["id"]] = {
            "score": score,
            "note": note,
            "tok_s": round(tokens / (duration / 1e9), 1) if duration else 0,
            "tokens": tokens,
            "seconds": round(time.monotonic() - started, 1),
            "answer": answer[:2000],
        }
    speeds = [row["tok_s"] for row in tasks.values() if row["tok_s"]]
    return {
        "model": model,
        "label": label or model.removeprefix("hf.co/"),
        "source": source,
        "date": datetime.now(timezone.utc).date().isoformat(),
        "gpu": gpu_name(),
        "load_seconds": round(warm.get("load_duration", 0) / 1e9, 1),
        "vram_gb": round(max(peak - before, 0), 1) if before is not None and peak is not None else None,
        "gpu_percent": gpu_percent,
        "avg_tok_s": round(sum(speeds) / len(speeds), 1) if speeds else 0,
        "total_score": sum(row["score"] for row in tasks.values()),
        "max_score": 10 * len(TASKS),
        "tasks": tasks,
    }


def save(result: dict) -> Path:
    RESULTS.mkdir(exist_ok=True)
    path = RESULTS / f"{slug(result['model'])}.json"
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def load_all() -> list[dict]:
    rows = [json.loads(path.read_text(encoding="utf-8")) for path in sorted(RESULTS.glob("*.json"))]
    return sorted(rows, key=lambda row: (-row["total_score"], -row["avg_tok_s"]))
