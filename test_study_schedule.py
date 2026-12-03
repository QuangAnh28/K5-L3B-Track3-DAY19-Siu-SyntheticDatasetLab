import itertools
import json
import unittest

from study_schedule import reset, step


class ScheduleTests(unittest.TestCase):
    def test_model_outputs(self):
        options = {"Toan": ["T2-1", "T3-1"], "Ly": ["T2-1", "T4-1"]}
        cases = [
            ('[["Toan","T3-1"],["Ly","T2-1"]]', "PASS", "Đủ môn"),
            ('[["Toan","T2-1"],["Ly","T4-1"]]', "PASS", "Đủ môn"),
            ('[["Toan","T2-1"],["Ly","T2-1"]]', "FAIL", "trùng ca"),
            ('[["Toan","T2-1"],["Toan","T3-1"]]', "FAIL", "nhiều lần"),
            ('[["Toan","T2-1"]]', "FAIL", "Thiếu môn"),
            ('[["Toan","T4-1"],["Ly","T2-1"]]', "FAIL", "không rảnh"),
            ('[["Su","T2-1"]]', "FAIL", "ngoài đề"),
            ('[["Toan",{}]]', "FAIL", "hai chuỗi"),
            ('{"status":"PASS"}', "FAIL", "mảng"),
            ('', "FAIL", "JSON"),
            # Bóc đúng một khối code bao trọn đầu ra; chữ thừa hoặc nhiều khối vẫn FAIL.
            ('```json\n[["Toan","T3-1"],["Ly","T2-1"]]\n```', "PASS", "Đủ môn"),
            ('```\n[["Toan","T3-1"],["Ly","T2-1"]]\n```', "PASS", "Đủ môn"),
            ('Đây là lịch:\n```json\n[["Toan","T3-1"],["Ly","T2-1"]]\n```', "FAIL", "JSON"),
            ('```json\n[["Toan","T3-1"]]\n```\n```json\n[["Ly","T2-1"]]\n```', "FAIL", "JSON"),
            ('```json\n[["Toan","T2-1"],["Ly","T2-1"]]\n```', "FAIL", "trùng ca"),
        ]
        for output, expected, reason in cases:
            with self.subTest(output=output):
                status, message = step(options, output)
                self.assertEqual(status, expected)
                self.assertIn(reason, message)

    def test_generated_tasks(self):
        for seed in range(100):
            with self.subTest(seed=seed):
                options = reset(seed)
                self.assertEqual(options, reset(seed))
                slots = next(s for s in itertools.product(*options.values())
                             if len(set(s)) == len(s))
                output = json.dumps(list(zip(options, slots)))
                self.assertEqual(step(options, output)[0], "PASS")
