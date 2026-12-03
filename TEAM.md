# Team

LAB 19 · Dataset từ environment của bạn. Nhóm 1–3 người · 105 phút trong buổi · nộp 12:45–13:00.

Hai phần: **environment** (task + verifier) và **dataset** (sinh → chấm → lọc). Nộp ba thứ: code, dataset, README một trang. Cách chấm: [RUBRIC.md](RUBRIC.md).

## Thông tin nhóm

- Tên nhóm (không dấu, không khoảng trắng): Chưa chốt
- Lớp: L3B
- Nơi nộp: [Repo GitHub của nhóm](https://github.com/QuangAnh28/K5-L3B-Track3-DAY19-Siu-SyntheticDatasetLab)
- Task nhóm chọn: Xếp lịch học cho một học sinh theo giờ rảnh của từng môn.

## Thành viên

| STT | Họ và tên | MSSV | Vai |
| --: | --------- | ---- | --- |
| 1 | Nguyễn Quốc Quang Anh | 2A202604120 | Xây dựng environment và verifier |
| 2 | Lê Ngọc Khánh | 2A202603804 | Sinh, chấm và lọc dataset |
| 3 | | | |

Hai thành viên cùng chọn task, thống nhất điều kiện đúng và một ví dụ đầu vào/đầu ra trước khi viết code. Khi ghép hai phần, cả hai cùng kiểm tra vài mẫu PASS và FAIL, đối chiếu số liệu và rà soát bài nộp.

## NguyenQuocQuangAnh-2A202604120

### Phần việc phụ trách

- Xây dựng môi trường gồm trạng thái ban đầu, thao tác được phép và cách cập nhật trạng thái.
- Viết verifier trả PASS hoặc FAIL kèm lý do. Thử ít nhất một đáp án sai có vẻ hợp lệ, ghi nhận kết quả và sửa verifier nếu đáp án đó lọt qua.
- Viết phần mô tả task, điều kiện chấm và kết quả ca thử trong README.

### Đóng góp và bằng chứng

Đã xây dựng [môi trường xếp lịch và verifier](study_schedule.py). Khi hai môn cùng chọn một ca mà từng môn đều rảnh, verifier trả FAIL vì lịch của học sinh bị trùng. Khi một môn xuất hiện hai lần để bù cho môn bị thiếu, verifier cũng trả FAIL.

Chạy `python -m unittest -v test_study_schedule` để kiểm tra lại [10 đầu ra mẫu và khả năng giải của 100 đề](test_study_schedule.py). Cả hai nhóm kiểm thử đều đạt. Có dùng Codex hỗ trợ viết code, kiểm thử và tài liệu.

## LeNgocKhanh-2A202603804

### Phần việc phụ trách

- Viết code cho model chạy nhiều lượt, lưu đầu ra từng lượt và gọi verifier để chấm.
- Tạo dataset từ các mẫu được giữ. Lưu riêng vài mẫu bị loại kèm lý do và đối chiếu số lượt sinh, số giữ, số loại.
- Viết phần số liệu, cách chạy lại và giới hạn dữ liệu trong README.

### Đóng góp và bằng chứng

- [`generate_runs.py`](generate_runs.py) gọi model `liquid/lfm-3-1.7b:free` (OpenRouter, miễn phí). Mỗi lượt được chấm bằng `step` và ghi vào [`data/runs.jsonl`](data/runs.jsonl). Có thể chạy tiếp khi bị ngắt và gọi song song.
- [`build_dataset.py`](build_dataset.py) chấm lại toàn bộ lượt từ đầu ra gốc (dừng nếu lệch với status đã lưu), bỏ trùng lịch theo đề, nhóm lý do FAIL và thống kê theo đề.
- Thêm `unwrap_fence` vào [`study_schedule.py`](study_schedule.py), kèm 5 ca kiểm thử. Lý do: model thật bọc đáp án trong khối code. Hàm chỉ bóc đúng một khối bao trọn đầu ra.
- Sinh 120 lượt (40 đề × 3). Kết quả: 116 PASS, 4 FAIL, giữ 77 mẫu không trùng. Cả 4 lượt bị loại đều là lỗi định dạng, có trong [`data/rejected_samples.jsonl`](data/rejected_samples.jsonl). Ví dụ: `s14/r0` xếp lịch đúng nhưng có câu tiếng Trung sau khối code, nên bị loại.
- Tính lại số liệu không cần key: `python build_dataset.py`. Kết quả ra 120 lượt, 116 PASS, 77 giữ, 4 loại.
- Sự cố đã ghi trong README: lần chạy thử đầu dùng `max_tokens=256` nên trả về 30/30 câu rỗng. Các lượt đó đã bị xóa, không có trong số liệu.
- Có dùng Claude Code hỗ trợ viết code, chạy pipeline và phần dataset trong README.

Mỗi thành viên ghi rõ phần chưa chạy và việc sử dụng AI hỗ trợ viết code (nếu có) trong mục cá nhân và README.
