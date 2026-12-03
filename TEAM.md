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

Sau khi thực hiện, bổ sung đường dẫn code và dataset, lệnh tính lại số liệu và ví dụ mẫu bị loại.

Mỗi thành viên ghi rõ phần chưa chạy và việc sử dụng AI hỗ trợ viết code (nếu có) trong mục cá nhân và README.
