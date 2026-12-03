"""Phần 2a: cho model chạy nhiều lượt trong môi trường xếp lịch, ghi lại mọi lượt.

Chỉ dùng thư viện chuẩn. Hai cách gọi model, đều miễn phí:
  --provider openrouter   model `:free` trên OpenRouter, key đặt trong biến môi trường OPENROUTER_API_KEY
  --provider ollama       model chạy local qua Ollama, không cần API key

    python generate_runs.py --provider openrouter --model liquid/lfm-3-1.7b:free --seeds 0-9 --k 3
    python generate_runs.py --provider ollama --model qwen2.5:1.5b --seeds 0-9 --k 3

Mỗi lượt là một dòng trong data/runs.jsonl:
    {id, seed, run, provider, model, temperature, max_tokens, sample_seed, prompt, raw_output,
     finish_reason, completion_tokens, status, reason, latency_s}

Chạy lại cùng lệnh sẽ bỏ qua các id đã có (chạy tiếp được nếu bị ngắt).
Đầu ra gốc của model được lưu nguyên văn và chấm bằng `study_schedule.step`.
`finish_reason = "length"` nghĩa là model bị cắt vì hết token: build_dataset.py tách riêng các lượt này.
"""

from __future__ import annotations

import argparse
import json
import os
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from study_schedule import prompt, reset, step

RUNS_FILE = Path("data/runs.jsonl")


def parse_seeds(text: str) -> list[int]:
    """'0-9' -> [0..9]; '1,5,7' -> [1,5,7]."""
    seeds: list[int] = []
    for part in text.split(","):
        if "-" in part:
            lo, hi = part.split("-", 1)
            seeds.extend(range(int(lo), int(hi) + 1))
        else:
            seeds.append(int(part))
    return seeds


def _post(url: str, body: dict, headers: dict) -> dict:
    """POST JSON, thử lại tối đa 6 lần khi lỗi mạng hoặc 429/5xx."""
    for attempt in range(6):
        request = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"),
                                         headers={"Content-Type": "application/json", **headers}, method="POST")
        try:
            with urllib.request.urlopen(request, timeout=600) as response:
                return json.loads(response.read().decode("utf-8"))
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as error:
            if attempt == 5 or (isinstance(error, urllib.error.HTTPError) and error.code in (400, 401, 402, 403, 404)):
                raise
            wait = 5 * 2 ** attempt
            print(f"    lỗi gọi API ({str(error)[:80]}), thử lại sau {wait}s", flush=True)
            time.sleep(wait)
    raise RuntimeError("unreachable")


def call_openrouter(model: str, text: str, temperature: float, sample_seed: int, max_tokens: int) -> tuple[str, str, int]:
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        raise SystemExit("Thiếu biến môi trường OPENROUTER_API_KEY.")
    data = _post("https://openrouter.ai/api/v1/chat/completions",
                 {"model": model, "messages": [{"role": "user", "content": text}],
                  "temperature": temperature, "seed": sample_seed, "max_tokens": max_tokens},
                 {"Authorization": f"Bearer {key}"})
    if "choices" not in data:
        raise RuntimeError(str(data)[:200])
    choice = data["choices"][0]
    return (choice["message"].get("content") or "", choice.get("finish_reason") or "",
            int(data.get("usage", {}).get("completion_tokens") or 0))


def call_ollama(host: str, model: str, text: str, temperature: float, sample_seed: int, max_tokens: int) -> tuple[str, str, int]:
    data = _post(host.rstrip("/") + "/api/generate",
                 {"model": model, "prompt": text, "stream": False,
                  "options": {"temperature": temperature, "seed": sample_seed, "num_predict": max_tokens}}, {})
    return data.get("response", ""), data.get("done_reason", ""), int(data.get("eval_count") or 0)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--provider", choices=("openrouter", "ollama"), default="openrouter")
    parser.add_argument("--model", default="liquid/lfm-3-1.7b:free")
    parser.add_argument("--seeds", default="0-9", help="ví dụ 0-9 hoặc 1,5,7")
    parser.add_argument("--k", type=int, default=3, help="số lượt độc lập cho mỗi đề")
    parser.add_argument("--temperature", type=float, default=0.8)
    parser.add_argument("--max-tokens", type=int, default=8000,
                        help="model suy luận cần nhiều token trước khi trả lời")
    parser.add_argument("--workers", type=int, default=4, help="số lời gọi song song")
    parser.add_argument("--host", default="http://localhost:11434", help="địa chỉ Ollama")
    parser.add_argument("--out", type=Path, default=RUNS_FILE)
    args = parser.parse_args()

    args.out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if args.out.exists():
        done = {json.loads(line)["id"] for line in args.out.read_text(encoding="utf-8").splitlines() if line}
    todo = [(seed, run) for seed in parse_seeds(args.seeds) for run in range(args.k)
            if f"{args.model}|s{seed}|r{run}" not in done]
    print(f"{len(todo)} lượt cần chạy ({len(done)} lượt đã có trong {args.out}) · {args.provider}:{args.model} "
          f"· temperature={args.temperature} · max_tokens={args.max_tokens} · workers={args.workers}", flush=True)

    def one(seed: int, run: int) -> dict:
        task = reset(seed)
        text = prompt(task)
        sample_seed = seed * 1000 + run
        started = time.perf_counter()
        if args.provider == "openrouter":
            raw, finish, tokens = call_openrouter(args.model, text, args.temperature, sample_seed, args.max_tokens)
        else:
            raw, finish, tokens = call_ollama(args.host, args.model, text, args.temperature, sample_seed, args.max_tokens)
        status, reason = step(task, raw)
        return {"id": f"{args.model}|s{seed}|r{run}", "seed": seed, "run": run, "provider": args.provider,
                "model": args.model, "temperature": args.temperature, "max_tokens": args.max_tokens,
                "sample_seed": sample_seed, "prompt": text, "raw_output": raw, "finish_reason": finish,
                "completion_tokens": tokens, "status": status, "reason": reason,
                "latency_s": round(time.perf_counter() - started, 2)}

    lock = threading.Lock()
    with args.out.open("a", encoding="utf-8", newline="\n") as file, ThreadPoolExecutor(args.workers) as pool:
        futures = {pool.submit(one, seed, run): (seed, run) for seed, run in todo}
        for index, future in enumerate(as_completed(futures), 1):
            seed, run = futures[future]
            try:
                row = future.result()
            except Exception as error:  # lượt lỗi hạ tầng: không ghi, chạy lại lệnh sẽ thử lại
                print(f"  [{index}/{len(todo)}] seed={seed} run={run} LỖI GỌI MODEL, bỏ qua: {str(error)[:100]}", flush=True)
                continue
            with lock:
                file.write(json.dumps(row, ensure_ascii=False) + "\n")
                file.flush()
            print(f"  [{index}/{len(todo)}] seed={seed} run={run} {row['status']}: {row['reason']} "
                  f"(finish={row['finish_reason']}, {row['completion_tokens']} tok, {row['latency_s']}s)", flush=True)


if __name__ == "__main__":
    main()
