# Bảng rủi ro dự án StudyBuddy

Nhóm ghi lại các rủi ro có thể làm dự án trễ hoặc hỏng, chấm mức độ, chọn cách xử lý và xem lại ở buổi retro cuối mỗi sprint (Retro #90–#94, #46).

Mức độ = khả năng xảy ra × thiệt hại nếu xảy ra.

| Mã | Rủi ro | Hậu quả | Mức độ | Cách xử lý | Trạng thái (12/12) | Bằng chứng |
|---|---|---|---|---|---|---|
| R1 | Phụ thuộc Gemini | API chậm hoặc lỗi thì không tạo được thẻ | Cao | Có nút thử lại, tài liệu vẫn được giữ, báo lỗi rõ cho người dùng | Đang theo dõi | US09 thử lại khi tạo nội dung thất bại (#60) |
| R2 | Lộ API key | Key Gemini bị đẩy lên GitHub | Cao | Key chỉ nằm ở backend; từ Sprint 1, CI chặn PR có key trong `.env.example` | Đã kiểm soát | CI chạy test backend (#23) |
| R3 | Quyền riêng tư | Tài liệu học được gửi sang dịch vụ AI | Trung bình | Chỉ gửi phần chữ cần thiết; kế hoạch: báo người dùng trước khi gửi | Đang theo dõi | Chưa có issue riêng |
| R4 | PDF scan | Không đọc được chữ trong file scan | Trung bình | Chấp nhận: chỉ nhận PDF có chữ, báo rõ khi file là ảnh scan; OCR không làm trong dự án này | Đã chấp nhận | OCR cho PDF scan đóng, không làm (#83) |
| R5 | Việc dồn vào vài người | Một người vắng là sprint chậm | Cao | Nhận việc ngay ngày đầu sprint; PR nào cũng có người khác review | Đã giảm | Retro các sprint (#90–#94, #46) |

## Cách dùng

- Cuối mỗi sprint, Scrum Master mở bảng này ở buổi retro và cập nhật cột trạng thái.
- Rủi ro mới thì thêm một dòng với mã tiếp theo (R6, R7…).
- Rủi ro đã xử lý xong vẫn giữ lại trong bảng để theo dõi.
