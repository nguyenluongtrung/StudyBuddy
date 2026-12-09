# Walkthrough 4 nhiệm vụ theo persona (10/12/2026)

> **Đây là thử nội bộ của nhóm, không phải usability test với người dùng thật.**
> Người trong nhóm nhập vai 2 persona, đi qua 4 nhiệm vụ của kế hoạch Sprint 6 trên app chạy ở máy,
> và ghi lại chỗ người dùng có thể vướng (cognitive walkthrough). Kết quả là giả thuyết, cần kiểm lại với người thật.

## Cách làm

- App chạy bằng `docker compose` ở máy, nhánh `main` ngày 10/12, có `GEMINI_API_KEY` thật.
- Mỗi nhiệm vụ được chạy qua API của backend để đo kết quả và thời gian.
- Phần giao diện được đánh giá bằng cách đi theo các trang mà người dùng sẽ bấm qua, đọc nhãn, nút và thông báo lỗi trong code frontend.
- Hai persona dưới đây là **persona tạm**, suy từ mô tả sản phẩm. Khi có `docs/product/personas-jtbd.md` thì thay bằng persona chính thức.

| Persona tạm | Mô tả | Nhiệm vụ trọng tâm |
|---|---|---|
| Lan | Sinh viên năm 2, ôn thi cuối kỳ một mình, có sẵn ghi chú bài giảng, ít thời gian | 1, 2, 3 |
| Minh | Sinh viên hay học nhóm, muốn gửi bộ ôn tập cho bạn cùng lớp | 1, 4 |

## Kết quả từng nhiệm vụ

| # | Nhiệm vụ | Làm được? | Đo được | Vấn đề | Issue |
|---|---|---|---|---|---|
| 1 | Đăng ký và đăng nhập | Có | Đăng ký 0,2–0,4 giây | Đăng ký xong bị đưa về trang đăng nhập, phải gõ lại tài khoản | #40 |
| 2 | Tạo study set từ ghi chú, chờ app sinh flashcard và quiz | Có | Sinh nội dung mất 10,2 giây, ra 7 flashcard và 5 câu hỏi từ ghi chú khoảng 450 ký tự | Người mới phải tạo môn học trước; lúc chờ chỉ có dòng chữ nhỏ ở chân form | #41, #42 |
| 3 | Ôn flashcard một lượt rồi làm một quiz | Có | 7 lượt ôn flashcard đều thành công; quiz 5 câu nộp được | Chưa thấy vấn đề | |
| 4 | Lấy mã chia sẻ và gửi cho người khác tham gia | Có | Mã 12 ký tự; người nhận tham gia và thấy set | Người nhận phải gõ tay mã, không có link mời; nút tham gia không có trên menu | #43 |

Cả 4 nhiệm vụ đều làm xong được. Các vấn đề nằm ở số bước và ở phản hồi khi chờ, chưa có lỗi chặn người dùng.

## Giả thuyết cần kiểm với người dùng thật

1. Người dùng mới bỏ cuộc ở bước tạo study set đầu tiên vì phải tạo môn học trước (#41).
2. Trong 10 giây chờ sinh nội dung, người dùng tưởng app bị treo và bấm lại hoặc rời trang (#42).
3. Người nhận mã chia sẻ gõ sai hoặc không tìm thấy chỗ nhập mã (#43).
4. Giao diện toàn tiếng Anh (`<html lang="en">`) làm sinh viên Việt Nam chậm hơn ở các nhiệm vụ trên. Chưa ghi issue, chờ kết quả với người thật.

## Usability test với người dùng thật

PLACEHOLDER (Trung, Thắng, Khoa): mỗi người thử với 2 người theo `docs/usability/usability-test.md`.
Ghi số người thử thật, nhiệm vụ nào làm được, mất bao lâu, vướng ở đâu, và đối chiếu với 4 giả thuyết trên.
