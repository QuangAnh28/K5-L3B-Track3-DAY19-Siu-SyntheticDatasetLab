"""One-turn study scheduling task. Uses only the Python standard library."""

import json
import random
import re


COURSES = ("Toan", "Ly", "Hoa", "Van", "Anh", "Sinh")
SLOTS = tuple(f"T{day}-{period}" for day in range(2, 6) for period in (1, 2))


def reset(seed):
    """Create a reproducible task with an empty schedule and a feasible solution."""
    rng = random.Random(seed)
    reserved = rng.sample(SLOTS, len(COURSES))
    options = {}
    for course, slot in zip(COURSES, reserved):
        alternatives = [other for other in SLOTS if other != slot]
        options[course] = sorted([slot] + rng.sample(alternatives, rng.randint(0, 2)))
    return options


def prompt(options):
    return (
        "Xếp mỗi môn đúng một buổi, chọn một ca trong danh sách của môn. "
        "Mỗi ca chỉ dùng một lần. Trả về duy nhất một mảng JSON gồm các cặp "
        '[môn, ca], ví dụ một cặp là ["Toan","T2-1"]. Các lựa chọn: '
        + json.dumps(options, ensure_ascii=False)
    )


def verify(options, schedule):
    if not isinstance(schedule, list):
        return "FAIL", "Lịch phải là một mảng các cặp [môn, ca]."

    assigned = set()
    occupied = {}
    for entry in schedule:
        if (not isinstance(entry, list) or len(entry) != 2
                or not all(isinstance(value, str) for value in entry)):
            return "FAIL", "Mỗi mục phải gồm hai chuỗi [môn, ca]."
        course, slot = entry
        if course not in options:
            return "FAIL", f"Môn ngoài đề: {course}."
        if course in assigned:
            return "FAIL", f"Môn {course} xuất hiện nhiều lần."
        if slot not in options[course]:
            return "FAIL", f"{course} không rảnh ở ca {slot}."
        if slot in occupied:
            return "FAIL", f"{course} trùng ca {slot} với {occupied[slot]}."
        assigned.add(course)
        occupied[slot] = course

    missing = sorted(set(options) - assigned)
    if missing:
        return "FAIL", "Thiếu môn: " + ", ".join(missing) + "."
    return "PASS", "Đủ môn, đúng giờ rảnh và không trùng ca."


_FENCE = re.compile(r"\A\s*```(?:json)?[ \t]*\n(.*?)\n?```\s*\Z", re.DOTALL)


def unwrap_fence(output):
    """Bóc đúng một khối ```json ... ``` bao trọn đầu ra; chữ ngoài khối hoặc nhiều khối thì giữ nguyên."""
    match = _FENCE.match(output)
    if match and "```" not in match.group(1):
        return match.group(1)
    return output


def step(options, output):
    """Submit the model's raw text once and grade the resulting schedule."""
    try:
        schedule = json.loads(unwrap_fence(output))
    except (ValueError, RecursionError):
        return "FAIL", "Không đọc được lịch JSON."
    return verify(options, schedule)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Xếp lịch học cho một học sinh")
    parser.add_argument("seed", type=int)
    args = parser.parse_args()
    options = reset(args.seed)
    print(prompt(options))
    print(*step(options, input()), sep=" — ")
