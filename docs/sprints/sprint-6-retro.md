# Retrospective Sprint 6 (08/12 đến 12/12/2026)

Số liệu chốt ngày 11/12/2026 từ `python scripts/burndown.py` và `python scripts/pr_stats.py`.
Ngày 12/12 chạy lại hai lệnh này và cập nhật các số bên dưới.
Ý kiến từng người lấy từ comment trong issue #46.

## 1. Kết quả sprint

| Chỉ số | Giá trị | Nguồn |
|---|---|---|
| Story point đã cam kết | 31 | [burndown](../metrics/burndown.md) |
| Story point đã xong (velocity) | 21 (68%) | [burndown](../metrics/burndown.md) |
| Issue đã đóng / còn mở | 11 / 6 | [burndown](../metrics/burndown.md) |
| Tổng điểm cam kết theo ngày | 16 → 23 → 31 → 31 | [burndown](../metrics/burndown.md) |
| PR đã mở / đã merge | 14 / 13 | [số liệu PR](../metrics/pr-stats.md) |
| PR có review của người khác | 0 (0%) | [số liệu PR](../metrics/pr-stats.md) |
| PR có comment "merge không review" | 7 | [số liệu PR](../metrics/pr-stats.md) |
| Thời gian mở → merge, trung vị | 0,1 giờ | [số liệu PR](../metrics/pr-stats.md) |
| PR theo người | Khoa 12, Thắng 2, Trung 0 | [số liệu PR](../metrics/pr-stats.md) |
| Vấn đề usability ghi nhận | 4 (#40 đến #43), từ walkthrough nội bộ | [walkthrough](../usability/walkthrough-2026-12-10.md) |
| Lỗi mới phát hiện | 1 (#44) | [số liệu 10/12](../metrics/metrics-2026-12-10.md) |

Issue Sprint 6 còn mở lúc chốt số: #17, #18, #19, #21, #35, #46.

## 2. Ý kiến từng người

| Người | Giữ lại | Bỏ đi | Thử mới |
|---|---|---|---|
| Trung | chưa có ý kiến | chưa có ý kiến | chưa có ý kiến |
| Thắng | chưa có ý kiến | chưa có ý kiến | chưa có ý kiến |
| Khoa | chưa có ý kiến | chưa có ý kiến | chưa có ý kiến |

Ai comment trong #46 thì thay dòng của mình bằng đúng nội dung đã comment.

## 3. Những gì số liệu cho thấy

Phần này chỉ ghi điều đọc được từ số liệu. Nhóm thảo luận và quyết định ở mục 4.

1. **Phạm vi sprint tăng gần gấp đôi.** Tổng điểm cam kết đi từ 16 lên 31 trong 3 ngày đầu, vì issue mới (lỗi, usability, việc thêm) được đưa thẳng vào milestone. Đường "còn lại" vì thế không đi xuống như đường lý tưởng.
2. **Chưa có review nào.** 0 trên 14 PR được người khác review. Luật "review là việc phụ, quá 24 giờ thì tự merge" giúp không ai phải chờ, nhưng thực tế PR được merge sau trung vị 0,1 giờ, trước khi ai kịp xem.
3. **Việc dồn vào một người.** 12 trên 14 PR là của Khoa. Rủi ro R5 (việc dồn vào một người) trong kế hoạch chưa giảm.
4. **Usability mới kiểm nội bộ.** Walkthrough theo vai persona tìm được 4 vấn đề, nhưng chưa có buổi thử với người dùng thật, nên 4 giả thuyết trong file walkthrough chưa được kiểm.
5. **CI chạy ổn.** Mọi PR từ #24 trở đi đều qua `Backend tests`. Chỉ số này không cần làm gì thêm.

## 4. Việc cho Sprint 7

PLACEHOLDER (cả nhóm, trong buổi Sprint Review): chọn từ 2 đến 3 việc cải tiến từ mục 2 và mục 3, mỗi việc có người nhận và cách đo.
Ví dụ cách đo: tỉ lệ PR có review, số PR của mỗi người, tổng điểm cam kết thay đổi bao nhiêu sau ngày 1.

PLACEHOLDER (Trung): quyết định issue nào còn mở thì chuyển sang Sprint 7, issue nào bỏ.
