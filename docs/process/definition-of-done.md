# Definition of Done

Tài liệu này ghi cách nhóm hiểu chữ "xong". Mỗi dòng dưới đây trả lời được bằng có hoặc không.
Còn dòng nào là "không" thì việc đó chưa xong, chưa được kéo sang cột Done.

Áp dụng từ Sprint 6 (08/12/2026). Muốn đổi thì mở issue, cả nhóm đồng ý rồi mới sửa file này.

## 1. Một issue sẵn sàng để làm

Trước khi kéo issue từ Backlog sang To Do:

- [ ] Có user story dạng "Là <ai>, tôi muốn <làm gì>, để <được lợi gì>".
- [ ] Có ít nhất 2 acceptance criteria, mỗi tiêu chí kiểm được.
- [ ] Có story point (1, 2, 3 hoặc 5) và label `sp:*` tương ứng.
- [ ] Có người nhận (assignee) và thuộc milestone của sprint.
- [ ] Ước lượng trên 5 điểm thì đã tách thành nhiều issue nhỏ hơn.

## 2. Một PR xong

- [ ] Nhánh đặt tên `<loại>/<số-issue>-<mô-tả>`.
- [ ] Mô tả PR theo template, dòng đầu có `Closes #<số-issue>`.
- [ ] Đạt hết acceptance criteria của issue. Mục nào chưa đạt thì ghi rõ lý do trong PR.
- [ ] Các check của GitHub Actions đều xanh. `Backend tests` chạy với mọi PR, `Frontend build` chạy khi PR có sửa `frontend/`.
- [ ] Sửa code backend thì có test mới hoặc test đã sửa đi kèm.
- [ ] Không có `.env`, API key, mật khẩu hay dữ liệu cá nhân trong diff.
- [ ] Thêm tài liệu trong `docs/` thì đã thêm một dòng vào bảng trong `docs/README.md`.

PR đạt các dòng trên là việc đó tính xong cho người làm, kể cả khi chưa merge.
Review là việc phụ. PR mở quá 24 giờ chưa ai review thì người viết tự merge và comment "merge không review".

## 3. Một issue xong

- [ ] PR liên quan đã merge vào `main` và issue tự đóng.
- [ ] Thẻ trên board nằm ở cột Done.

## 4. Một sprint xong

- [ ] Mọi issue trong milestone đã đóng, hoặc đã chuyển sang milestone sau kèm lý do.
- [ ] Có Sprint Review trong `docs/sprints/sprint-<số>-review.md`.
- [ ] Có Retrospective trong `docs/sprints/sprint-<số>-retro.md`, ghi ít nhất một việc sẽ thử ở sprint sau.
- [ ] Đã cập nhật burndown và velocity bằng story point thật.

## Xong về mặt sản phẩm

Các mục trên chỉ nói code và tài liệu đã xong. Với tính năng cho người dùng, nhóm coi là xong hẳn khi:

- người dùng thật đã làm được việc đó trong buổi usability test hoặc trên số liệu `report_metrics`, hoặc
- nhóm kết luận tính năng không giúp gì cho người dùng và quyết định bỏ.

Mỗi tính năng như vậy ghi giả thuyết và ngưỡng đo trước khi làm, để cuối sprint biết là đạt hay không.
