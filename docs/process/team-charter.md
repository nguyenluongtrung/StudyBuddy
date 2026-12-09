# Team charter của nhóm StudyBuddy

Charter trả lời hai câu: nhóm làm gì, và nhóm làm việc với nhau thế nào.
Phần 1 ít thay đổi. Phần 2 đến 4 sẽ đổi sau mỗi lần retro, mỗi lần đổi ghi vào mục 5.

Chỗ ghi **PLACEHOLDER** là nhóm chưa chốt. Người được ghi tên bổ sung qua một PR.

## 1. Nhóm làm gì

| Mục | Nội dung |
|---|---|
| Sản phẩm | StudyBuddy: app học tập. Người dùng đưa ghi chú hoặc file vào, app sinh flashcard và quiz, có chia sẻ study set bằng mã và thách đấu quiz với bạn. |
| Người dùng chính | PLACEHOLDER (Trung): persona chính, lấy từ `docs/product/personas-jtbd.md` khi file này có. |
| Vấn đề / JTBD | PLACEHOLDER (Trung): JTBD chính, lấy từ cùng file trên. |
| Thành công đo bằng | Số liệu lệnh `python manage.py report_metrics` (study set mỗi người, mã chia sẻ đã dùng, thách đấu đã xong) và kết quả usability test. Ngưỡng đạt: PLACEHOLDER (Trung chốt cùng giả thuyết Demand/Usability). |

## 2. Thành viên và vai trò

| Người | GitHub | Vai trò Scrum | Phần báo cáo |
|---|---|---|---|
| Nguyễn Lương Trung | nguyenluongtrung | Product Owner: giữ backlog và thứ tự ưu tiên, nói thay người dùng | 1. Product & Design Thinking |
| Văn Vĩnh Chiến Thắng | poollynight | Developer | 2. Requirements & System Modeling |
| Chung Quang Anh Khoa | khoachung169 | Scrum Master: giữ board, quy trình và số liệu | 3. Agile Management & Analytics |

Ai cũng có thể viết code và tài liệu. Vai trò chỉ nói ai chịu trách nhiệm chính cho phần nào.

## 3. Nhóm làm việc thế nào

Chia theo bốn nhóm việc của khoá Managing an Agile Team.

| Nhóm việc | Thực hành đang dùng |
|---|---|
| Learning | Persona và JTBD; usability test với người dùng thật (Sprint 6, ngày 4); kết quả ghi thành issue có label `usability` |
| Deciding | Sprint 5 ngày; issue viết dạng user story có acceptance criteria; story point 1, 2, 3, 5; PO xếp thứ tự ưu tiên; board 4 cột Backlog, To Do, In Progress, Done |
| Building | Mỗi issue một nhánh và một PR; GitHub Actions chạy test backend với mọi PR và build frontend khi PR sửa `frontend/`; không commit `.env` hay API key |
| Managing | Sprint Review và Retrospective cuối sprint; burndown và velocity tính từ story point; việc chia để không ai phải chờ ai |

### Luật làm việc

- Việc nào cũng bắt đầu bằng issue, theo [template user story](../../.github/ISSUE_TEMPLATE/user-story.md).
- Một việc tính là xong theo [Definition of Done](definition-of-done.md).
- Review là việc phụ. PR mở quá 24 giờ chưa ai review thì người viết tự merge và comment "merge không review".
- Cuối ngày ai cũng kéo thẻ của mình sang đúng cột trên board.
- Chi tiết từng sprint nằm trong `docs/sprints/`, ví dụ [kế hoạch Sprint 6](../sprints/sprint-6-plan.md).

## 4. Công cụ và liên lạc

| Việc | Công cụ |
|---|---|
| Code, issue, PR, review | GitHub repo này |
| Board | GitHub Projects (khoachung169, project 1) |
| Test tự động | GitHub Actions |
| Slide báo cáo | Canva, mỗi người sửa phần mình |
| Nhắn tin hằng ngày | PLACEHOLDER (Khoa): kênh nhóm đang dùng |
| Giờ trùng nhau để họp ngắn | PLACEHOLDER (cả nhóm) |
| Thời hạn trả lời tin nhắn | PLACEHOLDER (cả nhóm) |

Quyết định về sản phẩm (làm gì trước, bỏ gì): Trung chốt. Quyết định về cách làm việc: cả nhóm bàn trong retro, đổi thì sửa file này.

## 5. Nhật ký thay đổi

| Ngày | Thay đổi | Vì sao |
|---|---|---|
| 09/12/2026 | Tạo charter | Sprint 6, issue #32 |
