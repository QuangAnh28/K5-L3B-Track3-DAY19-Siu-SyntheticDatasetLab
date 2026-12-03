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

Verifier chấm đúng kỳ vọng trên 15 đầu ra viết sẵn (4 PASS, 11 FAIL), gồm 5 ca khối code mô tả ở dưới. Với 100 seed từ 0 đến 99, phép duyệt độc lập tìm được ít nhất một lịch hợp lệ cho mỗi đề và verifier chấp nhận cả 100 lịch. Các con số này đo kết quả kiểm thử, không phải kết quả của model.

**Khối code.** Model thật bọc gần như mọi đáp án trong ```` ```json … ``` ````, nên `step` gọi `unwrap_fence` trước khi đọc JSON. Hàm chỉ bóc khi **đúng một** khối code bao trọn đầu ra. Có chữ ngoài khối hoặc có hai khối thì vẫn FAIL, để một model "lười" không thể viết lịch sai rồi nộp thêm khối thứ hai sửa lại. Model thật đã làm đúng việc này ở `s8/r2` và bị loại.

## Sinh và lọc dataset

[`generate_runs.py`](generate_runs.py) gọi model, chấm từng lượt bằng `step` và ghi mọi lượt vào [`data/runs.jsonl`](data/runs.jsonl). Mỗi lượt có seed, đầu ra gốc, status, reason, `finish_reason` và số token. [`build_dataset.py`](build_dataset.py) không gọi model mà chấm lại cả 120 lượt từ đầu ra gốc, dừng nếu kết quả lệch với status đã lưu, rồi xuất [`data/kept.jsonl`](data/kept.jsonl), [`data/rejected_samples.jsonl`](data/rejected_samples.jsonl) và [`data/stats.json`](data/stats.json).

```bash
OPENROUTER_API_KEY=... python generate_runs.py --seeds 0-39 --k 3 --workers 16   # gọi model
python build_dataset.py                                                           # tính lại số liệu, không cần key
```

Model `liquid/lfm-3-1.7b:free` trên OpenRouter là model miễn phí: mức dùng của key không tăng sau khi chạy. Các tham số là temperature 0.8, seed mẫu `seed*1000+run`, `max_tokens` 8000. Đây là model suy luận: trung vị 3474 token và 39 giây mỗi lượt.

| Đo | Kết quả |
|---|---|
| Lượt sinh | 40 đề × 3 lượt = **120** |
| PASS / FAIL | **116 / 4** (pass rate 96,7%) |
| Giữ (PASS bỏ trùng lịch trong cùng đề) | **77** mẫu (39 lượt PASS trùng lịch bị gộp) |
| FAIL theo lý do | 4 lỗi định dạng; 0 lỗi xếp lịch; 0 lượt bị cắt vì hết token |
| Theo đề | 4 đề vừa PASS vừa FAIL (công thức `1−pᵏ−(1−p)ᵏ` dự đoán 9,7%), 36 đề toàn PASS, 0 đề toàn FAIL |

Bốn mẫu bị loại nằm trong `rejected_samples.jsonl`:
- `s6/r1`: lập luận bằng văn xuôi, không có JSON.
- `s8/r2`: JSON hỏng, sau đó thêm khối thứ hai "sửa lại".
- `s14/r0`: lịch đúng nhưng có một câu tiếng Trung sau khối code.
- `s31/r0`: thừa một dấu `]`.

**Sự cố đã loại khỏi số liệu:** lần chạy thử đầu dùng `max_tokens=256`. Model tiêu hết số token đó cho phần suy luận nên trả về 30/30 câu rỗng. Các lượt này đã bị xóa, không có trong bảng trên.

**Giới hạn:**
- Task quá dễ với model này (96,7%). Chỉ 4 đề có cặp PASS/FAIL dùng được cho DPO hoặc RL.
- Mọi FAIL đều là lỗi định dạng. Các điều kiện xếp lịch của verifier (trùng ca, sai giờ, thiếu môn) chưa bị model thật vi phạm lần nào.
- Phạm vi nhỏ: một model, 40 đề, k = 3. Dataset chỉ giữ đáp án cuối, không giữ chuỗi suy luận.
- Model `:free` có thể đổi hoặc ngừng phục vụ, và `seed` của API không bảo đảm kết quả xác định. Vì vậy chạy lại có thể ra số khác, nhưng `build_dataset.py` luôn tính lại đúng từ `runs.jsonl`.
- Hướng tiếp theo: tăng độ khó (nhiều môn hơn, ít ca rảnh hơn) hoặc dùng model không suy luận yếu hơn.

Phạm vi hiện tại gồm một học sinh, các ca dài bằng nhau. Phòng học, giáo viên và thời gian di chuyển nằm ngoài phạm vi chấm. Quang Anh dùng Codex hỗ trợ viết môi trường, verifier, kiểm thử và tài liệu. Khánh dùng Claude Code hỗ trợ viết `generate_runs.py`, `build_dataset.py`, `unwrap_fence` cùng các ca kiểm thử của nó, và phần dataset trong README.

[Phân công nhóm](TEAM.md) · [Tiêu chí chấm](RUBRIC.md) · [Hướng dẫn lab](guide/index.html)
