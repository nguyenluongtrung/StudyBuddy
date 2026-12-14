# Tài liệu dự án StudyBuddy

Thư mục này chứa tài liệu quản lý dự án và thiết kế: kế hoạch sprint, sơ đồ, kịch bản thử nghiệm và số liệu.
Hướng dẫn cài đặt và chạy app vẫn nằm ở [README.md](../README.md) ngoài thư mục gốc.

## Cấu trúc

| Thư mục | Nội dung | Ai cập nhật |
|---|---|---|
| [`sprints/`](sprints/) | Kế hoạch, Sprint Review và Retrospective của từng sprint | Trung (Review), Khoa (kế hoạch, Retro) |
| [`process/`](process/) | Cách nhóm làm việc: Definition of Done, team charter, bảng rủi ro | Khoa |
| `product/` | Persona, JTBD, positioning statement | Trung |
| [`diagrams/`](diagrams/) | ERD, sơ đồ kiến trúc, sequence diagram (Mermaid) | Thắng |
| `usability/` | Kịch bản usability test và ghi chép buổi thử | Trung |
| `metrics/` | Kết quả lệnh `report_metrics` theo ngày | Khoa |

Thư mục nào chưa có file thì sẽ được tạo trong PR đầu tiên thêm file vào đó.

## Danh sách tài liệu

| File | Mô tả | Trạng thái |
|---|---|---|
| [sprints/sprint-6-plan.md](sprints/sprint-6-plan.md) | Kế hoạch Sprint 6 (08/12 đến 12/12/2026) | Đã có |
| [process/definition-of-done.md](process/definition-of-done.md) | Definition of Done của nhóm | Đã có |
| [process/team-charter.md](process/team-charter.md) | Team charter: mục tiêu, vai trò, cách làm việc | Đã có |
| [process/risk-register.md](process/risk-register.md) | Bảng rủi ro R1–R5, xem lại ở retro mỗi sprint | Đã có |
| [metrics/burndown.md](metrics/burndown.md) | Burndown và velocity, sinh bằng `python scripts/burndown.py` | Đã có |
| [diagrams/erd.md](diagrams/erd.md) | ERD các model backend | Đã có |
| `product/personas-jtbd.md` | Persona, JTBD, positioning statement | Ngày 2 Sprint 6 |
| [diagrams/architecture.md](diagrams/architecture.md) | Kiến trúc và luồng sinh flashcard | Đã có |
| `usability/usability-test.md` | Kịch bản thử với người dùng | Ngày 3 Sprint 6 |
| [metrics/metrics-2026-12-10.md](metrics/metrics-2026-12-10.md) | Số liệu `report_metrics` sau walkthrough (database ở máy, chưa phải người dùng thật) | Đã có |
| [usability/walkthrough-2026-12-10.md](usability/walkthrough-2026-12-10.md) | Walkthrough 4 nhiệm vụ theo vai persona, thử nội bộ | Đã có |
| [metrics/pr-stats.md](metrics/pr-stats.md) | Số liệu PR của sprint, sinh bằng `python scripts/pr_stats.py` | Đã có |
| `sprints/sprint-6-review.md` | Sprint Review | Ngày 5 Sprint 6 |
| `sprints/sprint-6-retro.md` | Retrospective | Ngày 5 Sprint 6 |

Thêm file mới thì thêm một dòng vào bảng trên trong cùng PR.

## Quy ước

- Viết bằng Markdown. Sơ đồ dùng khối ` ```mermaid ` để GitHub vẽ trực tiếp.
- Tên file viết thường, nối bằng dấu gạch ngang, ví dụ `sprint-7-plan.md`.
- Không ghi API key, mật khẩu hay dữ liệu cá nhân của người thử vào tài liệu.
