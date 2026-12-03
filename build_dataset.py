"""Phần 2b: chấm lại mọi lượt, lọc dataset và in số liệu. Không gọi model.

    python build_dataset.py                  # đọc data/runs.jsonl

Đầu ra:
    data/kept.jsonl              mẫu PASS, bỏ trùng theo (seed, lịch đã chuẩn hóa)
    data/rejected_samples.jsonl  tối đa 5 mẫu bị loại cho mỗi loại lý do
    data/stats.json              toàn bộ số liệu in ra màn hình

Mọi lượt được chấm lại bằng `step(reset(seed), raw_output)`; nếu kết quả khác status đã lưu
trong runs.jsonl thì script dừng, nên số liệu luôn khớp với verifier hiện tại.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from study_schedule import reset, step, unwrap_fence

DATA = Path("data")

# Lý do của verifier -> loại lỗi (khớp theo chuỗi con trong reason của study_schedule.verify/step).
CATEGORIES = (
    ("Không đọc được lịch JSON", "format: không phải JSON"),
    ("phải là một mảng", "format: không phải mảng"),
    ("hai chuỗi", "format: mục sai dạng"),
    ("Môn ngoài đề", "môn ngoài đề"),
    ("xuất hiện nhiều lần", "lặp môn"),
    ("không rảnh", "sai giờ rảnh"),
    ("trùng ca", "trùng ca"),
    ("Thiếu môn", "thiếu môn"),
)


def category(status: str, reason: str, finish_reason: str = "") -> str:
    if status == "PASS":
        return "PASS"
    if finish_reason == "length":
        return "cắt cụt: hết token"          # lỗi ngân sách token, không phải model xếp sai
    for needle, name in CATEGORIES:
        if needle in reason:
            return name
    return "khác"


def canonical_schedule(raw_output: str) -> str:
    """Lịch PASS -> chuỗi chuẩn (sắp theo môn) để bỏ trùng."""
    return json.dumps(sorted(json.loads(unwrap_fence(raw_output))), ensure_ascii=False)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--runs", type=Path, default=DATA / "runs.jsonl")
    parser.add_argument("--model", help="chỉ lấy lượt của model này (mặc định: tất cả)")
    parser.add_argument("--rejected-per-category", type=int, default=5)
    args = parser.parse_args()

    rows = [json.loads(line) for line in args.runs.read_text(encoding="utf-8").splitlines() if line]
    if args.model:
        rows = [row for row in rows if row["model"] == args.model]
    if not rows:
        raise SystemExit("Không có lượt nào để tính.")

    # 1. Chấm lại từ đầu ra gốc; dừng nếu lệch với status đã lưu.
    for row in rows:
        status, reason = step(reset(row["seed"]), row["raw_output"])
        if (status, reason) != (row["status"], row["reason"]):
            raise SystemExit(f"Chấm lại lệch ở {row['id']}: {status}/{reason} != {row['status']}/{row['reason']}")
        row["category"] = category(status, reason, row.get("finish_reason", ""))

    # 2. Mẫu giữ: PASS, bỏ trùng theo (seed, lịch chuẩn hóa).
    kept, seen = [], set()
    for row in rows:
        if row["status"] != "PASS":
            continue
        key = (row["seed"], canonical_schedule(row["raw_output"]))
        if key in seen:
            continue
        seen.add(key)
        kept.append({"id": row["id"], "seed": row["seed"], "model": row["model"],
                     "prompt": row["prompt"], "response": row["raw_output"]})

    # 3. Mẫu bị loại: vài mẫu mỗi loại lý do.
    rejected, per_category = [], Counter()
    for row in rows:
        cat = row["category"]
        if cat != "PASS" and per_category[cat] < args.rejected_per_category:
            per_category[cat] += 1
            rejected.append({"id": row["id"], "seed": row["seed"], "category": cat,
                             "reason": row["reason"], "raw_output": row["raw_output"]})

    # 4. Số liệu theo lượt và theo đề.
    by_seed = defaultdict(list)
    for row in rows:
        by_seed[row["seed"]].append(row["status"] == "PASS")
    n_runs = len(rows)
    n_pass = sum(row["status"] == "PASS" for row in rows)
    ks = Counter(len(v) for v in by_seed.values())
    p = n_pass / n_runs
    k = max(ks, key=ks.get)
    stats = {
        "models": sorted({row["model"] for row in rows}),
        "tasks": len(by_seed),
        "runs_per_task": dict(sorted(ks.items())),
        "runs_total": n_runs,
        "pass": n_pass,
        "fail": n_runs - n_pass,
        "pass_rate": round(p, 3),
        "kept_unique": len(kept),
        "fail_by_category": dict(Counter(r["category"] for r in rows if r["status"] != "PASS").most_common()),
        "tasks_with_any_pass": sum(any(v) for v in by_seed.values()),
        "tasks_mixed_pass_fail": sum(any(v) and not all(v) for v in by_seed.values()),
        "tasks_all_pass": sum(all(v) for v in by_seed.values()),
        "tasks_all_fail": sum(not any(v) for v in by_seed.values()),
        "expected_mixed_fraction_1-p^k-(1-p)^k": round(1 - p ** k - (1 - p) ** k, 3),
    }

    DATA.mkdir(exist_ok=True)
    for name, items in (("kept.jsonl", kept), ("rejected_samples.jsonl", rejected)):
        with (DATA / name).open("w", encoding="utf-8", newline="\n") as file:
            file.writelines(json.dumps(item, ensure_ascii=False) + "\n" for item in items)
    (DATA / "stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"Model: {', '.join(stats['models'])} · {stats['tasks']} đề · lượt/đề: {stats['runs_per_task']}")
    print(f"Sinh {n_runs} lượt · PASS {n_pass} · FAIL {n_runs - n_pass} · pass rate {p:.1%}")
    print(f"Giữ {len(kept)} mẫu PASS không trùng → data/kept.jsonl")
    print("FAIL theo lý do:")
    for cat, count in stats["fail_by_category"].items():
        print(f"  {cat:28s} {count}")
    print(f"Theo đề: có ≥1 PASS {stats['tasks_with_any_pass']} · vừa PASS vừa FAIL {stats['tasks_mixed_pass_fail']} "
          f"· toàn PASS {stats['tasks_all_pass']} · toàn FAIL {stats['tasks_all_fail']}")
    print(f"Tỉ lệ đề vừa PASS vừa FAIL: thực tế {stats['tasks_mixed_pass_fail'] / stats['tasks']:.1%} "
          f"· công thức 1-p^k-(1-p)^k với k={k}: {stats['expected_mixed_fraction_1-p^k-(1-p)^k']:.1%}")
    print(f"{len(rejected)} mẫu bị loại kèm lý do → data/rejected_samples.jsonl · số liệu → data/stats.json")


if __name__ == "__main__":
    main()
