# ERD StudyBuddy

Sơ đồ mô tả dữ liệu nghiệp vụ lưu trong PostgreSQL. `User` là model xác thực mặc định của Django (`auth_user`). Tên thực thể theo Django models, còn hậu tố `_id` chỉ cột khóa ngoại trong cơ sở dữ liệu.

```mermaid
erDiagram
    User ||..o{ Subject : owns
    User ||..o{ StudySet : owns
    Subject ||..o{ StudySet : groups
    User ||..o{ StudySetParticipant : joins
    StudySet ||..o{ StudySetParticipant : has
    StudySet ||..o{ StudyMaterial : contains
    StudySet ||..o{ Question : contains
    StudySet ||..o{ Flashcard : contains
    StudyMaterial o|..o{ Question : source_material
    StudyMaterial o|..o{ Flashcard : source_material

    User ||..o{ QuizAttempt : takes
    StudySet ||..o{ QuizAttempt : supports
    QuizAttempt ||..o{ QuizAttemptQuestion : snapshots
    Question o|..o{ QuizAttemptQuestion : original_question
    StudySet ||..o{ QuizChallenge : supports
    User ||..o{ QuizChallenge : challenger
    User ||..o{ QuizChallenge : opponent
    QuizAttempt o|..o| QuizChallenge : challenger_attempt
    QuizAttempt o|..o| QuizChallenge : opponent_attempt

    User ||..o{ FlashcardReviewSession : practices
    StudySet ||..o{ FlashcardReviewSession : supports
    FlashcardReviewSession ||..o{ FlashcardReview : records
    Flashcard o|..o{ FlashcardReview : original_flashcard
    User ||..o{ FlashcardSchedule : follows
    Flashcard ||..o{ FlashcardSchedule : scheduled_for

    User ||..o{ ExamPlan : owns
    ExamPlan ||..o{ ExamPlanStudySet : selects
    StudySet ||..o{ ExamPlanStudySet : selected_by

    User {
        int id PK
        string username UK
    }
    Subject {
        bigint id PK
        int owner_id FK
        string name
    }
    StudySet {
        bigint id PK
        int owner_id FK
        bigint subject_id FK
        string title
        string generation_status
        string share_code UK "nullable"
    }
    StudySetParticipant {
        bigint id PK
        bigint study_set_id FK
        int user_id FK
        datetime joined_at
    }
    StudyMaterial {
        bigint id PK
        bigint study_set_id FK
        string kind
        string file
        text extracted_text
        string status
    }
    Question {
        bigint id PK
        bigint study_set_id FK
        bigint source_material_id FK "nullable"
        text prompt
        json options
        smallint correct_index
    }
    Flashcard {
        bigint id PK
        bigint study_set_id FK
        bigint source_material_id FK "nullable"
        text front
        text back
    }
    QuizAttempt {
        bigint id PK
        bigint study_set_id FK
        int user_id FK
        string status
        smallint correct_count
        smallint total_count
    }
    QuizAttemptQuestion {
        bigint id PK
        bigint attempt_id FK
        bigint question_id FK "nullable"
        smallint position
        text prompt
        json options
        smallint correct_index
        smallint selected_index "nullable"
    }
    QuizChallenge {
        bigint id PK
        bigint study_set_id FK
        int challenger_id FK
        int opponent_id FK
        bigint challenger_attempt_id FK, UK "nullable"
        bigint opponent_attempt_id FK, UK "nullable"
        json questions
    }
    FlashcardReviewSession {
        bigint id PK
        bigint study_set_id FK
        int user_id FK
        datetime started_at
    }
    FlashcardReview {
        bigint id PK
        bigint session_id FK
        bigint flashcard_id FK "nullable"
        text front
        text back
        string feedback
    }
    FlashcardSchedule {
        bigint id PK
        int user_id FK
        bigint flashcard_id FK
        date due_on
        smallint known_streak
    }
    ExamPlan {
        bigint id PK
        int owner_id FK
        string title
        date exam_date
    }
    ExamPlanStudySet {
        bigint id PK
        bigint examplan_id FK
        bigint studyset_id FK
    }
```

## Ràng buộc cần lưu ý

- Các cặp cột duy nhất gồm `Subject(owner_id, name)`, `StudySetParticipant(study_set_id, user_id)`, `QuizAttemptQuestion(attempt_id, position)` và `FlashcardSchedule(user_id, flashcard_id)`. `ExamPlanStudySet` biểu diễn bảng trung gian `study_sets_examplan_study_sets` do Django tạo với cặp duy nhất `(examplan_id, studyset_id)`.
- `StudySet.owner_id` phải trùng chủ sở hữu của `Subject`. Người tham gia được lưu riêng trong `StudySetParticipant`. `share_code` là thuộc tính tùy chọn và duy nhất của `StudySet`.
- `QuizChallenge` có hai khóa ngoại bắt buộc cho người thách đấu và đối thủ. Mỗi bên có một liên kết `OneToOneField` tùy chọn đến `QuizAttempt`. Tính duy nhất áp dụng riêng cho từng cột. Model kiểm tra lượt làm bài thuộc đúng người chơi và study set.
- Các liên kết tùy chọn tới tài liệu nguồn, câu hỏi gốc, flashcard gốc và lượt làm bài dùng `SET_NULL` khi bản ghi được tham chiếu bị xóa. Bản chụp trong `QuizAttemptQuestion`, `FlashcardReview` và `QuizChallenge` vẫn lưu nội dung tương ứng.

Đối chiếu với model của [subjects](../../backend/apps/subjects/models.py), [study sets](../../backend/apps/study_sets/models.py) và [các migration của study sets](../../backend/apps/study_sets/migrations/).
