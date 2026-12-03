# Lab 19 · Xếp lịch học cho một học sinh

Model cần xếp sáu môn vào tám ca từ thứ Hai đến thứ Năm. Mỗi môn học một ca, có từ một đến ba ca rảnh. Một lịch hợp lệ phải xếp đủ mỗi môn đúng một lần, trong giờ rảnh của môn và không trùng ca với môn khác. Ví dụ, `T2-1` là ca đầu tiên của thứ Hai.

## Chạy môi trường

Dùng Python 3 và thư viện chuẩn. Chạy `python study_schedule.py 19` để xem đề của seed 19, rồi nhập lịch trên một dòng JSON. Với đề minh họa chỉ có hai môn, nếu Toán rảnh ở T2-1 hoặc T3-1 và Lý chỉ rảnh ở T2-1, một lời giải là `[["Toan","T3-1"],["Ly","T2-1"]]`.

Trong [môi trường](study_schedule.py), `reset(seed)` bắt đầu lượt mới với danh sách ca rảnh. Bộ sinh dành cho mỗi môn một ca riêng trước khi thêm lựa chọn khác, nên đề luôn có lời giải. Model nhận đề qua `prompt` và thực hiện một hành động là nộp toàn bộ lịch. Hàm `step` đọc JSON và gọi `verify` để kiểm tra lịch cuối.

## Nối với phần sinh dataset

```python
from study_schedule import reset, prompt, step

task = reset(19)
model_input = prompt(task)
# Khánh gửi model_input cho model và lấy nguyên văn phản hồi vào raw_output.
status, reason = step(task, raw_output)
```

Lưu seed, đầu ra gốc, status và reason cho từng lượt để chấm lại. Có thể dùng lại cùng task cho nhiều lượt độc lập.

## Kết quả thử verifier

Chạy `python -m unittest -v test_study_schedule` để tái hiện [các ca kiểm thử](test_study_schedule.py). Trong đề hai môn cùng rảnh ở T2-1, lịch xếp cả hai vào T2-1 bị chấm FAIL vì trùng ca. Lịch liệt kê Toán hai lần ở hai ca rảnh khác nhau cũng bị chấm FAIL vì lặp môn.

Verifier chấm đúng kỳ vọng trên 10 đầu ra viết sẵn (2 PASS, 8 FAIL). Với 100 seed từ 0 đến 99, phép duyệt độc lập tìm được ít nhất một lịch hợp lệ cho mỗi đề và verifier chấp nhận cả 100 lịch. Các con số này đo kết quả kiểm thử. Số lượt model sinh, số mẫu giữ và số mẫu loại sẽ do Khánh cập nhật sau khi chạy pipeline.

Phạm vi hiện tại gồm một học sinh, các ca dài bằng nhau. Phòng học, giáo viên và thời gian di chuyển nằm ngoài phạm vi chấm. Quang Anh dùng Codex hỗ trợ viết môi trường, verifier, kiểm thử và tài liệu.

[Phân công nhóm](TEAM.md) · [Tiêu chí chấm](RUBRIC.md) · [Hướng dẫn lab](guide/index.html)
