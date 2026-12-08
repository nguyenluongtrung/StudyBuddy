# Kế hoạch Sprint 6 của StudyBuddy (5 ngày, 08/12 đến 12/12/2026)

## Mục tiêu

Mỗi người mỗi ngày làm một việc nhỏ trên GitHub: mở một issue rồi làm một PR cho issue đó.
Hết 5 ngày, nhóm có số liệu thật cho báo cáo. Sprint có issue và story point, burndown đi theo ngày, và có số đo từ người dùng thật.

Không làm tính năng lớn. Mỗi việc mất khoảng 1 đến 2 giờ.

**Không việc nào phải chờ người khác.** Mỗi người làm xong phần của mình là xong ngày đó, kể cả khi bạn khác chưa làm.

## Phân vai (đề xuất, nhóm chốt lại)

| Người | Vai trò Scrum | Phần báo cáo | GitHub |
|---|---|---|---|
| Nguyễn Lương Trung | Product Owner, giữ backlog và thứ tự ưu tiên | 1. Product & Design Thinking | nguyenluongtrung |
| Văn Vĩnh Chiến Thắng | Developer | 2. Requirements & System Modeling | poollynight (cần xác nhận) |
| Chung Quang Anh Khoa | Scrum Master, giữ board và số liệu | 3. Agile Management & Analytics | khoachung169 |

## Luật chung

1. Việc nào cũng bắt đầu bằng một issue có user story, acceptance criteria và story point (1, 2, 3 hoặc 5). Story point ghi ngay trong nội dung issue. Có label `sp:*` rồi thì gắn thêm.
2. Nhánh đặt tên `<loại>/<số-issue>-<mô-tả>`, ví dụ `docs/14-erd-diagram`.
3. PR ghi `Closes #<số>` để issue tự đóng khi merge.
4. Một việc tính là xong khi PR đã mở và đạt acceptance criteria của issue. Không cần chờ merge.
5. Review là việc phụ: ai rảnh thì review PR của bạn. PR mở quá 24 giờ mà chưa ai review thì người viết tự merge và comment "merge không review" để cuối sprint đếm được.
6. Không commit `.env` hay API key. Trong `.env.example`, ô key để trống.
7. Cuối ngày kéo thẻ trên board sang đúng cột.

## Tổng quan 5 ngày

| Ngày | Trung (PO) | Thắng (Dev) | Khoa (SM) |
|---|---|---|---|
| 1 · 08/12 | Viết 5 đến 7 issue user story, gán story point | Issue + PR: ERD bằng Mermaid | Dựng board, milestone, label, template issue và PR · GitHub Actions chạy test backend |
| 2 · 09/12 | Issue + PR: persona và JTBD | Issue + PR: test cho app `subjects` | Issue + PR: GitHub Actions build frontend · Issue + PR: Definition of Done |
| 3 · 10/12 | Issue + PR: kịch bản usability test | Issue + PR: sơ đồ kiến trúc và sequence diagram | Issue + PR: lệnh `report_metrics` kèm test · Issue + PR: team charter |
| 4 · 11/12 | Cho 2 người dùng thử app, ghi kết quả thành issue | Cho 2 người dùng thử app, ghi kết quả thành issue | Cho 2 người dùng thử app, chạy `report_metrics` · Issue + PR: script tính burndown từ issue |
| 5 · 12/12 | Sprint Review | Sửa 1 lỗi nhỏ | Retrospective, cập nhật burndown và velocity, bảng số liệu PR |

## Chi tiết từng ngày

### Ngày 1 (08/12): dựng quy trình

Khoa:
- Tạo GitHub Project (board) với 4 cột Backlog, To Do, In Progress, Done.
- Tạo milestone `Sprint 6` cho 08/12 đến 12/12.
- Thêm label `sp:1`, `sp:2`, `sp:3`, `sp:5`, `docs`, `test`, `ci`, `usability`.
- Issue + PR: thêm `.github/ISSUE_TEMPLATE/user-story.md` và `.github/pull_request_template.md`.
- Issue + PR: viết `.github/workflows/backend-tests.yml` chạy `python manage.py test` với service Postgres, cấu hình giống `docker-compose.yml`. Thêm một bước kiểm tra `GEMINI_API_KEY` trong `.env.example` phải để trống. Bước này giảm rủi ro R2 (lộ key). Việc này làm sớm từ ngày 2.

Trung:
- Viết 5 đến 7 issue dạng "Là <persona>, tôi muốn <việc>, để <lợi ích>", kèm acceptance criteria và story point. Lấy từ persona và JTBD của phần 1.
- Đưa cả 3 mục backlog còn tồn vào: OCR cho PDF scan, chia sẻ set lưu ở trình duyệt, chuyển dữ liệu cũ lên API.
- Xếp các issue theo thứ tự ưu tiên (ghi số thứ tự trong tiêu đề hoặc trong nội dung).

Thắng:
- Issue + PR: viết `docs/diagrams/erd.md`, vẽ ERD bằng Mermaid từ `backend/apps/*/models.py` (StudySet, Question, Flashcard, QuizAttempt, QuizChallenge, ExamPlan, Subject…).
- Hình này dùng luôn cho phần 2.

### Ngày 2 (09/12): sản phẩm và chất lượng code

Khoa:
- Issue + PR: viết `.github/workflows/frontend-build.yml` kiểm tra kiểu (`tsc --noEmit`) và chạy `npm run build` khi PR có sửa `frontend/`.
- Issue + PR: viết `docs/process/definition-of-done.md`: điều kiện xong cho issue, PR và cả sprint, mỗi dòng kiểm được.

Thắng:
- Issue + PR: viết `backend/apps/subjects/tests.py`, vì app này chưa có test. Khoảng 3 đến 4 test: tạo subject, xem danh sách, không xem được subject của người khác.

Trung:
- Issue + PR: viết `docs/product/personas-jtbd.md` gồm persona chính, JTBD và positioning statement của StudyBuddy. Dùng lại nội dung phần 1 của báo cáo.

### Ngày 3 (10/12): tài liệu và số liệu

Khoa:
- Issue + PR: thêm lệnh `python manage.py report_metrics` in số đếm từ database: số study set mỗi người, số mã chia sẻ đã tạo và đã dùng, số thách đấu đã tạo và đã xong.
- Viết test cho lệnh này trong cùng PR: tạo vài dữ liệu mẫu rồi kiểm số in ra.
- Các số này điền vào trang Child Stories & Analytics và Measuring Success.
- Issue + PR: viết `docs/process/team-charter.md` theo khoá Managing an Agile Team: mục tiêu nhóm, vai trò, thực hành Agile đang dùng, cách ra quyết định, giờ làm việc và kênh liên lạc.

Thắng:
- Issue + PR: viết `docs/diagrams/architecture.md` (Next.js gọi Django REST, Django dùng PostgreSQL và gọi Gemini), thêm một sequence diagram cho luồng tạo study set rồi Gemini sinh flashcard.

Trung:
- Issue + PR: viết `docs/usability/usability-test.md`. Lấy 4 nhiệm vụ ở ngày 4 làm khung, thêm lời dẫn cho người thử và vài câu hỏi sau buổi thử.

### Ngày 4 (11/12): thử với người dùng thật

Cả 3 người làm riêng, không cần chờ nhau. Mỗi người mời 2 người thử app, tổng cộng 6 người. Người thử làm 4 nhiệm vụ:

1. Đăng ký tài khoản và đăng nhập.
2. Tạo một study set từ ghi chú hoặc file của mình, chờ app sinh flashcard và quiz.
3. Ôn flashcard một lượt rồi làm một bài quiz.
4. Lấy mã chia sẻ và gửi cho người khác tham gia study set.

Mỗi vấn đề gặp phải ghi thành 1 issue có label `usability`: nhiệm vụ nào, người thử đã làm gì, kết quả ra sao.
Ghi đúng những gì đã xảy ra. Có ít người thử hơn dự kiến thì ghi đúng số người.

Khoa làm thêm:
- Chạy `report_metrics` sau buổi thử (chạy từ nhánh của mình nếu PR ngày 3 chưa merge), lưu kết quả vào `docs/metrics/metrics-2026-12-11.md` qua một PR.
- Issue + PR: viết script đọc issue của milestone bằng `gh`, tính story point còn lại theo ngày và velocity, xuất ra `docs/metrics/burndown.md`.

### Ngày 5 (12/12): Review và Retrospective

Thắng:
- Chọn 1 issue `usability` do chính mình ghi ở ngày 4, sửa và mở PR. Không có thì lấy 1 mục nhỏ trong backlog.

Trung:
- Viết Sprint Review trong `docs/sprints/sprint-6-review.md` theo trạng thái board lúc viết: issue đã xong, issue chưa xong, quyết định cho sprint sau.

Khoa:
- Mở 1 issue "Retro Sprint 6". Mỗi người comment 3 dòng: giữ lại, bỏ đi, thử mới.
- Viết `docs/sprints/sprint-6-retro.md` từ các comment đó. Ai chưa comment thì ghi "chưa có ý kiến", không chờ.
- Vẽ lại burndown và velocity bằng số issue và story point thật của Sprint 6 (chạy script ngày 4).
- Thêm vào retro một bảng số liệu PR: tổng số PR, số PR có review, số PR "merge không review", thời gian trung bình từ lúc mở đến lúc merge.

## Báo cáo dùng được gì từ sprint này

| Trang slide | Dữ liệu mới |
|---|---|
| Scrum Framework | Vai trò thật, có Sprint Review và Retro thật |
| Product Backlog, Scrum Board | Issue có story point, board trên GitHub |
| Burndown, Velocity | Story point theo ngày của Sprint 6, khỏi phải suy ra từ PR |
| Risk Management | R2 có biện pháp thật (CI chặn key), R5 giảm vì việc chia đều cho 3 người |
| Child Stories & Analytics, Measuring Success | Số đếm từ `report_metrics` và kết quả 6 người thử |
| Lessons Learned | Ghi chép retro thật, số PR được review và số PR "merge không review" |
| Phần 2 | ERD, kiến trúc, sequence diagram |
| Phần 1 | Persona, JTBD, và kết quả usability test để kiểm giả thuyết |
