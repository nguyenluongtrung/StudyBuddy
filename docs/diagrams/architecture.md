# Kiến trúc StudyBuddy

## Các thành phần hệ thống

```mermaid
flowchart LR
    Browser["Trình duyệt<br/>Giao diện Next.js"]
    Gemini["Gemini API"]

    subgraph Compose["Docker Compose · môi trường phát triển"]
        Next["Frontend<br/>Next.js App Router"]
        API["Backend<br/>Django REST Framework"]
        DB[("PostgreSQL")]
        Media[("Volume backend_media")]
    end

    Browser -->|"Tải giao diện từ cổng 3000"| Next
    Browser -->|"Gọi REST từ mã Next.js phía client<br/>/api · cổng 8000 · Bearer JWT"| API
    API -->|"Đọc và ghi qua Django ORM"| DB
    API -->|"Lưu và đọc tệp gốc"| Media
    API -->|"Gửi văn bản nguồn và nhận JSON"| Gemini
```

- Trong môi trường Docker Compose, Next.js phục vụ giao diện trên cổng 3000. Khi chạy trong trình duyệt, giao diện gọi Django theo `NEXT_PUBLIC_API_URL`, mặc định là `http://localhost:8000/api`.
- Django xác thực JWT và kiểm tra quyền truy cập. PostgreSQL lưu tài khoản, study set, văn bản đã trích, flashcard và câu hỏi. Tệp tải lên lưu trong `MEDIA_ROOT`, được gắn với volume `backend_media`.
- Django gọi Gemini từ backend bằng `GEMINI_API_KEY`. Văn bản gửi đi lấy từ tài liệu của study set đã lưu. Backend kiểm tra JSON trước khi lưu nội dung sinh ra.

## Luồng tạo study set và sinh flashcard

Luồng dưới đây bắt đầu khi sinh viên đã đăng nhập, chọn môn thuộc tài khoản mình và bật tùy chọn tạo flashcard. Nếu bật thêm quiz, các câu hỏi cũng được sinh trong yêu cầu thứ hai.

```mermaid
sequenceDiagram
    actor Student as Sinh viên
    participant UI as Next.js trong trình duyệt
    participant API as Django REST
    participant DB as PostgreSQL
    participant AI as Gemini API

    Student->>UI: Nhập ghi chú hoặc tải tệp rồi bấm lưu
    UI->>API: POST /api/study-sets/ (multipart, Bearer JWT)
    API->>API: Kiểm tra môn, tùy chọn và nguồn. Trích văn bản nếu có tệp.
    alt Dữ liệu không hợp lệ
        API-->>UI: 400, trả về lỗi xác thực dữ liệu
        UI-->>Student: Hiển thị lỗi trên biểu mẫu
    else Dữ liệu hợp lệ
        API->>DB: Lưu StudySet (pending) và StudyMaterial
        API-->>UI: 201, trả về study set có ID
        UI->>API: POST /api/study-sets/{id}/generate/ (Bearer JWT)
        API->>DB: Tìm set theo ID và chủ sở hữu, đọc văn bản đã lưu
        opt Có văn bản nguồn và đã cấu hình API key
            API->>AI: Gửi văn bản và các loại nội dung cần sinh
            AI-->>API: Trả JSON hoặc báo lỗi
        end
        API->>API: Kiểm tra kết quả và xác thực JSON nếu có
        alt Sinh nội dung thành công
            API->>DB: Ghi flashcard và câu hỏi đã chọn, cập nhật ready trong một giao dịch
            API-->>UI: 200, trả về set và nội dung đã lưu
        else Thiếu cấu hình hoặc sinh nội dung thất bại
            API->>DB: Ghi failed và thông báo lỗi
            API-->>UI: 502, trả về thông báo lỗi sinh nội dung
        end
        UI->>API: GET /api/study-sets/ để tải danh sách mới
        API-->>UI: Danh sách có trạng thái và nội dung hiện tại
        UI-->>Student: Mở chi tiết set, hiển thị flashcard hoặc nút thử lại
    end
```

Khi yêu cầu tạo set có tệp hợp lệ, backend lưu tệp gốc vào volume media và lưu bản ghi tài liệu vào PostgreSQL. Nếu sinh nội dung thất bại, người dùng có thể thử lại từ trang chi tiết bằng tài liệu đã lưu.

Đối chiếu với [Docker Compose](../../docker-compose.yml), [API client](../../frontend/src/lib/api/client.ts), [trình sửa study set](../../frontend/src/components/classroom/StudySetEditor.tsx), [serializer](../../backend/apps/study_sets/serializers.py), [API study set](../../backend/apps/study_sets/views.py) và [mã sinh nội dung](../../backend/apps/study_sets/generation.py). Xem [ERD](erd.md) để tra các quan hệ dữ liệu.
