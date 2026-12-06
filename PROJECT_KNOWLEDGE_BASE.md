# StudyBuddy Project Knowledge Base

Analysis date: December 5, 2026 (Asia/Saigon). Source baseline: local `main`, commit `527e9e8` (November 14, 2026).

This document reconstructs the product and system from the repository for academic reports, presentations, Agile artifacts, and diagrams. It does not claim that the team historically used the proposed processes or artifacts.

## Evidence, scope, and interpretation

- **Verified — source:** directly supported by code, migrations, configuration, tests, or local Git metadata. “Implemented” means a code path exists; it does not mean it was exercised successfully in this analysis.
- **Inference:** a reasonable interpretation of product purpose or likely user needs, without customer research evidence.
- **Proposal:** a recommendation, reconstructed requirement, experiment, or future artifact. It is not an existing feature or historical record.
- **Unknown:** information the inspected repository does not establish.

Scope includes the application source, route tree, shared components, client storage, API wrappers, all business models and migration stages, backend tests, Docker configuration, environment variable names, documentation, and available Git history. Dependency installations, generated `.next` output, uploaded media contents, private environment values, and local connector configuration contents are not product requirements evidence. Their private contents are intentionally not reproduced. The repository includes a frontend design skill and its license under `.agents/skills/frontend-design/`; these are development guidance, not proof of user research or a product feature. No existing application source was changed to produce this document.

**Verification performed:** the installed frontend TypeScript compiler completed `--noEmit --incremental false` successfully. Docker inspection could not access the Docker configuration/engine under the current permissions; local `python.exe` could not execute. Consequently backend tests, database migration application, the health endpoint, browser flows, a production build, and live Gemini generation were **not verified at runtime**. No external provider claims, current model availability, pricing, or service terms were independently verified.

### Evidence map

| Reference | Principal evidence |
|---|---|
| E1 — scope and local operation | `README.md`, `AGENTS.md`, `docker-compose.yml`, backend/frontend `Dockerfile` files |
| E2 — framework and security settings | `backend/config/settings.py`, `backend/config/urls.py`, `backend/requirements.txt`, `frontend/package.json`, `frontend/next.config.ts`, `frontend/tsconfig.json` |
| E3 — identity | `backend/apps/users/{models,serializers,views,urls,tests}.py`; `frontend/src/lib/api/{auth,client}.ts`; `frontend/src/lib/auth/tokens.ts` |
| E4 — subjects | `backend/apps/subjects/{models,serializers,views,urls,admin}.py`; `frontend/src/components/study/SubjectList.tsx` |
| E5 — study domain | `backend/apps/study_sets/{models,serializers,views,urls}.py` |
| E6 — generation and documents | `backend/apps/study_sets/{generation,extraction,signals,apps}.py` |
| E7 — exam planning | `backend/apps/study_sets/{exam_plans,exam_plan_urls}.py`; `frontend/src/lib/api/exam-plans.ts` |
| E8 — database evolution | `backend/apps/subjects/migrations/0001_initial.py`; `backend/apps/study_sets/migrations/0001_initial.py` through `0007_exam_plan.py` |
| E9 — client state and integration | `frontend/src/lib/study-data.ts`, `frontend/src/lib/api/{study-sets,subjects}.ts`, `frontend/src/components/classroom/useStudySets.ts` |
| E10 — navigation and interaction | `frontend/src/components/classroom/{ClassroomShell,ClassroomSelect,ExamDatePicker,StudySetEditor,ApiQuiz}.tsx`; `frontend/src/app/{globals,classroom}.css` |
| E11 — screens | `frontend/src/app/` route tree, detailed in section 7 |
| E12 — regression evidence | `backend/apps/users/tests.py`, `backend/apps/study_sets/tests.py` |

Brace notation in this map abbreviates multiple actual file paths, not a literal filename. Subsequent E references point to these source groups; specific endpoints and files are included where behavior warrants them.

## 1. Project Overview

### Product and business domain

**Verified:** StudyBuddy is an educational web application with “Study Buddy / Anime Classroom Edition” branding. Its main loop is to save study material, generate flashcards and questions through Gemini, practice, record personal feedback or quiz answers, and return for scheduled review. It supports private subjects, shared study sets, asynchronous two-person quiz challenges, and exam plans. The README also describes the monorepo as a learning exercise in connecting Django and Next.js. The Advanced Project Management course context comes from the supplied assignment, not an independently documented project charter. [E1, E5–E11]

**Category:** education technology; self-directed study, revision, and exam preparation. No commerce, institutional course management, grading authority, or paid subscription subsystem is implemented.

### Problems, users, and value

The following are **inferred problem statements and intended value**, not measured outcomes:

| Potential problem | Existing product response | Expected value to validate |
|---|---|---|
| Notes are lengthy and passive to reread | Pasted text/document extraction and generated study activities | Less preparation effort before active recall |
| Learners do not know what to revisit | Known/learning feedback, due dates, Review Today | More consistent revision and less forgotten material |
| Learners need feedback about mistakes | Configurable quizzes, scoring, explanations, answer review | Identify concepts requiring further practice |
| Preparing for an exam feels unstructured | Exam date, selected sets, daily new-card goal | A manageable daily study target |
| Friends repeat work preparing materials | Code-based access to one owner's set | Reuse a common resource while keeping practice private |
| Independent review can lack motivation | Asynchronous matching-question challenges | Encourage additional practice through peer interaction |

**Likely target users:** individual students or other learners with text-based notes. A classmate is the same account type acting as a recipient or opponent. These are role descriptions inferred from flows, not validated personas. There is no verified age range, school segment, enrollment scale, accessibility research, or market study.

**Potential stakeholders:** learners, material owners, invited participants, the application operator, developers/maintainers, the course assessor, and the AI provider. Educators or institutions could be future stakeholders, but have no dedicated application role. Responsibility for AI credentials and deployment belongs operationally to an administrator; no named team responsibility is evidenced.

### Objectives and differentiators

**Reconstructed objectives:** shorten the path from notes to practice; maintain user-specific learning records; support repeat review and exam preparation; allow controlled reuse with friends; provide an understandable full-stack course project.

**Existing combinations that may differentiate the experience:** a classroom visual theme; combined pasted notes plus an uploaded document; separate persistence for each participant's progress; challenge question snapshots; a due queue alongside exam pacing. These are feature observations, not proof of market uniqueness or superior learning outcomes. No validated business model, revenue stream, launch plan, or success target exists in the inspected sources.

## 2. User Roles and Permissions

### Actors and responsibilities

| Actor | Responsibility and relationships |
|---|---|
| Visitor | Registers, signs in, and can access the public health response; cannot use protected study APIs |
| Authenticated learner | Owns subjects and plans; creates sets; practices accessible sets; reads own profile |
| Study-set owner | Controls one set's metadata, source, generation, deletion, original download, and share code |
| Joined participant | Receives access through a sharing code; practices the owner's current content with separate progress |
| Challenger / opponent | Two distinct users with access to the same set; each completes an independent attempt from the saved challenge snapshot |
| Django staff / superuser | Uses Django admin subject to Django staff/model permissions; default User/Group administration and registered Subject administration are available |
| Operator / maintainer | Configures infrastructure, migrations, media, database, and backend-only AI settings; this is an operational actor, not a custom learner role |
| Gemini service | Returns structured study content to the backend; has no human account or browser session |

Owner, participant, challenger, and opponent are **resource-relative relationships**, not globally assigned roles or separate account classes. The app uses Django's built-in User; no custom teacher, school administrator, classroom, or global friend graph is present. The active classroom shell is `ClassroomShell.tsx`; `components/layout/Nav.tsx` is an older alternative not used by the current dashboard layout. [E3–E5, E10]

### Access matrix

“Own” means the requesting user owns that resource. “Accessible” means owned or joined. Staff status alone does not bypass the user-scoped REST querysets.

| Capability | Visitor | Signed-in learner / owner | Joined participant | Unrelated signed-in user | Staff through admin |
|---|---|---|---|---|---|
| Register / login / refresh with valid credentials | Yes | Yes | Yes | Yes | Same public endpoints |
| Read `/users/me/` | No | Self | Self | Self | Self through API |
| Subject list/create/update/delete | No | Own | Own subjects only | Own subjects only | Subject model permissions |
| Study-set create | No | Own subject required | Can create own separate set | Can create own separate set | No registered study-set admin evidenced |
| Read/list a particular set and material text | No | Own | Yes after join | No | API still scoped |
| Edit/delete/generate a particular set | No | Own | No | No | API still scoped |
| Download original uploaded file | No | Own | No | No | No dedicated admin download flow |
| Read/create/disable a set share code | No | Own | No | No | API still scoped |
| Join with a currently valid code | No | Yes; own set is a no-op | Yes; repeated join is idempotent | Yes if code supplied | Same API rules |
| Flashcard ratings / schedules | No | Own personal progress | Own personal progress | No access to that set | No learner-progress admin UI evidenced |
| Quiz attempts / results | No | Own attempts on accessible set | Own attempts on accessible set | No access to that set | API still scoped |
| List possible challenge players | No | Other accessible members | Owner and other members | No | API still scoped |
| Read/start a challenge | No | Only if one of its two players | Only if one of its two players | No | API still scoped |
| See opponent score | No | Only after both complete | Only after both complete | No | No separate leaderboard |
| Exam plans | No | Own, using accessible sets | Own, may include shared sets | Own plans only | No ExamPlan admin registration found |
| Health response | Yes | Yes | Yes | Yes | Yes |

**Authorization details:** protected REST endpoints default to `IsAuthenticated` with JWT. `StudySetViewSet.get_queryset()` permits memberships only for listed read/practice actions; mutations and downloads resolve against owned sets. Attempt queries additionally filter `user=request.user`; challenges filter either player. Exam plans filter owner and prefetch only accessible selected sets. Out-of-scope object requests generally become 404 rather than revealing existence. [E2, E5, E7]

**Privacy boundary:** blocking the original download does not hide its extracted text: `StudyMaterialSerializer` returns `content` and `extracted_text` to joined readers. Owners' usernames and available challenge players' usernames are deliberately visible. There is no member removal, leave-set, per-member expiry, or content-copy restriction API. Disabling a code blocks new joins but preserves existing memberships.

## 3. Functional Requirements

Status: **Implemented** = API/UI code exists as described; **Partial** = narrower than the broad feature label suggests; **Proposed** = recommendation only; **Unclear** = repository cannot establish it. Dependencies are functional prerequisites, not historical task sequencing.

| ID / module | Feature, purpose, input → output | Roles / business value | Status and dependencies / evidence |
|---|---|---|---|
| F01 Identity | Register username, email, password → persisted hashed-password user | Visitor; obtain personal workspace | Implemented; email format and minimum 8-character password; E3 |
| F02 Identity | Login/refresh credentials → access/refresh or replacement access token | Learner; authenticated continuity | Implemented; F01; remember-me storage choice; E3 |
| F03 Identity | Session check, current profile, sign out → identity display or login redirect | Learner; contextual navigation | Implemented read-only profile and client logout; no password reset/profile editing; E3, E10 |
| F04 Subjects | Name/color → owner-scoped subject CRUD and listing | Learner; organize sets | API implemented; UI lists/adds, including inline creation; no full UI edit/delete; E4 |
| F05 Collection | Collection/query/subject/sort → visible sets and counts | Owner/participant; find material | Implemented client filtering/sorting of API plus legacy local sets; F02; E9–E11 |
| F06 Authoring | Title, own subject, optional topic/course, notes/file, output flags → saved set/materials | Owner; retain source independently of generation | Implemented; F04; combined readable text required; E5–E6, E10 |
| F07 Extraction | `.txt`, `.md`, text PDF, `.pptx` → extracted text | Owner; reuse documents | Implemented; one file per current editor/save flow, 10 MiB limit; no OCR; E6 |
| F08 AI generation | Saved readable material/output flags → 1–24 cards and/or 1–10 four-option MCQs | Owner; reduce activity preparation effort | Implemented synchronous integration; requires configured provider; F06; E6 |
| F09 Maintenance | Edited notes/file/metadata → updated set; source changes mark `outdated` | Owner; maintain relevance | Implemented; explicit retry/regeneration on detail; F06/F08; E5, E10 |
| F10 Original retrieval | File material ID → authenticated attachment | Owner; recover uploaded original | Implemented owner-only; F06/F07; E5 |
| F11 Delete set | Confirmed set selection → deleted set, dependents, file cleanup | Owner; remove obsolete material | Implemented API and binder confirmation dialog; F06; E5–E6, E11 |
| F12 Flashcards | Accessible deck, flip/navigation, known/learning → personal latest-known state and review event | Owner/participant; active recall | Implemented, including keyboard controls and legacy browser progress; F08; E5, E9, E11 |
| F13 Due review | Accessible unscheduled/due cards and rating → queue reduction and future due date | Owner/participant; guide repeat practice | Implemented; F12; fixed intervals, no notifications; E5, E9, E11 |
| F14 Quizzes | Format/count/difficulty preference → snapshot attempt; answer/time → persisted answer | Owner/participant; structured self-assessment | Implemented; F08; available bank limits actual length; E5, E10 |
| F15 Results | Complete attempt → server score, correct answers, explanations; UI filters | Attempt owner; review mistakes | Implemented; F14; latest-attempt UI rather than full history browser; E5, E11 |
| F16 Sharing | Owner code generation/copy/disable; recipient code → membership | Owner/recipient; reuse a common resource | Implemented for API sets; F06/F02; no email invitation delivery; E5, E11 |
| F17 Challenges | Shared set, other member, count → challenge with question snapshot and player attempts | Two learners; peer practice | Implemented asynchronous challenge, compare and rematch; F14/F16; no live multiplayer; E5, E11 |
| F18 Exam plans | Title, current/future date, accessible set IDs → private plan and computed daily progress | Learner; pace preparation | Implemented CRUD; UI restricts selection to account sets with cards; F12; E7, E11 |
| F19 Overview/progress | Accessible collections/review/plan data → counts, recent sets, next active exam | Learner; decide next action | Partial as learning analytics: Progress contains inventory totals, not longitudinal mastery; E11 |
| F20 Legacy compatibility | Existing username-scoped browser data → local edit, flashcards, quizzes/results/review queue | Learner; continue using prior data | Implemented compatibility path; no server migration or sharing for local sets; E9–E11 |
| F21 Operations | Compose, environment, migrations, health/admin → runnable development services | Operator; demonstration and maintenance | Implemented development configuration; deployed production readiness is unclear; E1–E2 |
| F22 Future product work | Event instrumentation, richer progress, recovery, member control | Learner/operator; quality and measurement | Proposed only; see sections 6, 10, 11 |

Important qualifications: generated questions are currently balanced multiple-choice questions. “Difficulty” in quiz setup ranks the closest available questions; it does not generate new question difficulty. True/false and mixed formats can transform existing MCQs into statements. The model's `origin=manual` value does not establish a manual question/flashcard editor or a public content CRUD API. Material extraction status fields do not establish a background processing service. No authoritative planned backlog exists, so proposed work should not be described as committed roadmap scope.

### API inventory

All paths below include the `/api` prefix. Except public identity/health routes, authentication is required. `{s}` is a study-set ID; `{a}` is an attempt ID; `{c}` is a challenge ID. Generated router routes also supply framework metadata/OPTIONS behavior.

| Endpoint | Methods / behavior |
|---|---|
| `/health/` | GET public liveness JSON; does not query DB or provider |
| `/users/register/` | POST create account |
| `/users/me/` | GET current user |
| `/auth/login/`, `/auth/token/` | POST equivalent token-pair login endpoints |
| `/auth/token/refresh/` | POST replacement access token from refresh token |
| `/subjects/`, `/subjects/{id}/` | GET/POST collection; GET/PUT/PATCH/DELETE own detail |
| `/study-sets/`, `/study-sets/{s}/` | GET/POST collection; GET/PUT/PATCH/DELETE detail subject to read/owner rules |
| `/study-sets/{s}/generate/` | POST synchronous generation; ready sets return existing data |
| `/study-sets/{s}/materials/{id}/download/` | GET owner's uploaded original |
| `/study-sets/{s}/flashcard-progress/` | GET latest known IDs; POST validated personal rating |
| `/study-sets/review-today/` | GET accessible unscheduled and due cards |
| `/study-sets/{s}/quiz-attempts/` | POST start; GET latest personal attempt or null |
| `/study-sets/{s}/quiz-attempts/{a}/` | GET specific personal attempt |
| `/study-sets/{s}/quiz-attempts/{a}/answer/` | POST item ID, selected index, optional seconds |
| `/study-sets/{s}/quiz-attempts/{a}/finish/` | POST finish after every item is answered |
| `/study-sets/{s}/share-code/` | GET/POST/DELETE owner code |
| `/study-sets/join/` | POST normalized code → accessible set ID |
| `/study-sets/{s}/challenge-players/` | GET owner/members excluding requester |
| `/study-sets/challenges/` | GET challenges involving requester; POST create |
| `/study-sets/challenges/{c}/start/` | POST create or return requester's challenge attempt |
| `/exam-plans/`, `/exam-plans/{id}/` | GET/POST collection; GET/PATCH/DELETE own detail; PUT not enabled |

Evidence: `backend/config/urls.py`, subject and study-set routers, `StudySetViewSet` action decorators, and `ExamPlanViewSet.http_method_names`. `/admin/` is outside the API prefix. There is no REST logout, participant removal, separate challenge detail endpoint, analytics ingestion endpoint, or full quiz-attempt collection history endpoint.

## 4. Use Case Inventory

These are **reconstructed use cases**, not original signed-off specifications. The business rules (BR) below consolidate constraints referenced by each case.

| Rule | Source-supported constraint |
|---|---|
| BR01 | Protected operations require JWT authentication; private resources are filtered by requester |
| BR02 | Registration needs a valid email, unique username, and password of at least eight characters; university domain is not enforced |
| BR03 | A study set's subject must belong to its owner; subject names are unique per owner at DB level |
| BR04 | Set input needs nonblank combined readable material, at most 50,000 characters including the combining newline, and at least one selected output |
| BR05 | Upload extensions: `.txt`, `.md`, `.pdf`, `.pptx`; at most 10 × 1024 × 1024 bytes; unreadable or textless documents fail |
| BR06 | Only owner mutates, generates, downloads originals, or manages a share code; participants can read/practice |
| BR07 | Generation validates structured output before transactional replacement; ready generation endpoint is idempotent; notes/file submissions mark content outdated |
| BR08 | Quiz count 1–50, formats MCQ/true-false/mixed, difficulty 1–3; actual count can be lower than requested |
| BR09 | Answers are scoped to the user's attempt/item; finish needs all answers; completed attempts reject further API edits; answers/explanations withheld until completion |
| BR10 | Ratings are `known` or `learning` for a card in an accessible set; schedules are unique per user/card |
| BR11 | Learning resets streak and schedules tomorrow; consecutive known ratings schedule +3/+7/+14/+30 days, capped at streak four |
| BR12 | A code is 12 characters from a restricted alphabet; normalization accepts case, spaces and hyphens; repeat joins do not duplicate membership |
| BR13 | Disabling a code blocks future joins, not existing participants |
| BR14 | Challenge players must be distinct and have set access; questions are snapshotted; other score revealed only when both finish |
| BR15 | Exam plans are private, have a nonempty accessible-set selection, and accept today/future dates; progress is derived, not a saved daily task list |
| BR16 | Legacy data remains browser-local and username-namespaced; it cannot use API sharing/challenges/plans without an unimplemented migration |

### UC01 — Register account

- **Actors:** visitor (primary), identity API (supporting).
- **Objective:** establish an individual study workspace.
- **Preconditions / trigger:** registration page reachable; visitor submits credentials.
- **Main flow:** enter username/email/password → validate → `create_user` hashes password → return public user fields → navigate to login.
- **Alternatives:** preserve a safe intended destination through registration/login; user returns to sign-in.
- **Exceptions:** duplicate username, malformed email, short password, or network failure; error shown and account creation not reported as successful.
- **Postconditions / rules:** user exists, password not returned, user is not automatically logged in; BR02.
- **Evidence:** `users/serializers.py`, `users/views.py`, `(auth)/register/page.tsx`; POST `/api/users/register/`.

### UC02 — Sign in and reach intended page

- **Actors:** learner (primary), token API and classroom shell (supporting).
- **Objective:** securely access personal and joined study resources.
- **Preconditions / trigger:** account exists; submit login form.
- **Main flow:** enter username/password and optional remember choice → request pair → save tokens in selected browser storage → set active study user → redirect to safe local `next` or dashboard → validate current identity.
- **Alternatives:** show/hide password; remember-me uses localStorage instead of sessionStorage.
- **Exceptions:** wrong credentials show error; failed session check offers retry for connection errors; expired session redirects to sign-in.
- **Postconditions / rules:** authenticated shell displays learner identity; BR01.
- **Evidence:** `(auth)/login/page.tsx`, `lib/api/auth.ts`, `ClassroomShell.tsx`; POST `/api/auth/login/`, GET `/api/users/me/`.

### UC03 — Renew session or sign out

- **Actors:** learner (primary), API client and token API (supporting).
- **Objective:** continue authorized work or end local access.
- **Preconditions / trigger:** a protected JSON request returns 401, or learner selects Sign out.
- **Main flow:** client coalesces refresh requests → sends saved refresh token → replaces access token → retries original request once. Sign-out clears both token stores and active-user marker → login.
- **Alternatives:** no refresh token means session-expired handling; remember choice determines replacement storage.
- **Exceptions:** failed renewal clears tokens; connection failure surfaces an error. Original-file download uses a separate fetch without this refresh retry.
- **Postconditions / rules:** renewed access or no locally active credentials; no server token revocation is implemented; BR01.
- **Evidence:** `lib/api/client.ts`, `lib/auth/tokens.ts`, `ClassroomShell.tsx`; POST `/api/auth/token/refresh/`.

### UC04 — Manage personal subjects

- **Actors:** learner (primary), subject API (supporting).
- **Objective:** organize owned study sets.
- **Preconditions / trigger:** signed in; opens Subjects or adds a subject inside editor.
- **Main flow:** list own subjects → enter name → create owner-linked record → update list/select new subject.
- **Alternatives:** REST clients can retrieve/update/delete owned subjects; choose an existing subject in editor.
- **Exceptions:** blank/invalid input, uniqueness conflict, unauthorized access, network failure. Dedicated SubjectList handles errors less fully than the editor.
- **Postconditions / rules:** subject available for new sets; deletion cascades to attached sets and their dependent records; BR01/BR03.
- **Evidence:** `subjects/`, `SubjectList.tsx`, `StudySetEditor.tsx`; `/api/subjects/` and detail.

### UC05 — Browse and find study material

- **Actors:** learner (primary), collection API/browser storage (supporting).
- **Objective:** find a set to review or maintain.
- **Preconditions / trigger:** authenticated shell; open binder or submit topbar search.
- **Main flow:** load accessible API sets and existing local sets → filter by search/subject → select sort → open set.
- **Alternatives:** no sets prompts creation; no matching results prompts search adjustment; shared cards identify their owner.
- **Exceptions:** API error is displayed while available local sets may remain; invalid/deleted set resolves to not-found UI.
- **Postconditions / rules:** selected accessible set page or understandable empty state; BR01/BR06/BR16.
- **Evidence:** `useStudySets.ts`, `(dashboard)/study-sets/page.tsx`, `ClassroomShell.tsx`; GET `/api/study-sets/`.

### UC06 — Create a study set from notes and/or document

- **Actors:** owner (primary), subject API and extraction service (supporting).
- **Objective:** preserve course material and prepare it for practice.
- **Preconditions / trigger:** signed in; own subject selected/created; Save & Generate.
- **Main flow:** enter title, metadata, material and output choices → validate → multipart create → extract file if present → atomically save set/material rows → request generation (UC07) → detail page.
- **Alternatives:** notes only, file only, or both; flashcards only, quiz only, or both.
- **Exceptions:** no own subject, unreadable/unsupported/oversized file, excessive text, missing material/output, API failure. Generation failure after creation preserves the saved source.
- **Postconditions / rules:** owned set and readable materials exist independently of generation outcome; BR03–BR05.
- **Evidence:** `StudySetEditor.tsx`, `study_sets/serializers.py`, `extraction.py`; POST `/api/study-sets/`.

### UC07 — Generate or retry study activities

- **Actors:** owner (primary), Gemini (secondary), backend generator.
- **Objective:** derive reusable recall and self-assessment material.
- **Preconditions / trigger:** saved source; owner requests generation or editor calls it after create.
- **Main flow:** read extracted source → call configured provider with structured schema → validate counts/text/options → lock set → replace generated cards/questions transactionally → mark ready → refresh collection.
- **Alternatives:** already ready returns current data; failed/outdated set can retry; generate selected output types only.
- **Exceptions:** missing key/source, timeout/provider error, invalid response → safe generation error and failed status; existing generated content is not replaced before validation succeeds.
- **Postconditions / rules:** ready generated data or preserved source with failure details; BR06/BR07.
- **Evidence:** `generation.py`, `StudySetViewSet.generate`, detail page; POST `/api/study-sets/{s}/generate/`.

### UC08 — Update a study set

- **Actors:** owner (primary), backend/local persistence (supporting).
- **Objective:** keep the material current.
- **Preconditions / trigger:** existing owned set; Save changes.
- **Main flow:** load source and metadata → edit → PATCH → update metadata/materials → mark outdated when notes/file supplied → return to detail → optionally UC07.
- **Alternatives:** metadata-only edit retains generation status; replacement file removes previous material and schedules physical cleanup; legacy editor regenerates local heuristic activities.
- **Exceptions:** participant edit blocked; validation/network failure retains form with error; no blank combined material permitted.
- **Postconditions / rules:** updated source; old activities remain until regeneration; BR03–BR07/BR16.
- **Evidence:** `StudySetEditor.tsx`, `StudySetSerializer.update`; PATCH `/api/study-sets/{s}/`.

### UC09 — Download original material

- **Actors:** owner (primary), media storage (secondary).
- **Objective:** retrieve the uploaded original.
- **Preconditions / trigger:** owned file material exists; Download source.
- **Main flow:** fetch owner-only download route with bearer token → stream attachment → browser downloads temporary blob.
- **Alternatives:** no file means no download control; joined participant can read extracted material through API but cannot download original.
- **Exceptions:** missing material, inaccessible set, expired token, storage/network failure; error shown.
- **Postconditions / rules:** local downloaded copy without changing study data; BR01/BR06.
- **Evidence:** `StudySetViewSet.download`, `downloadStudyMaterial`; GET `/api/study-sets/{s}/materials/{id}/download/`.

### UC10 — Delete a study set

- **Actors:** owner (primary), database/file cleanup (supporting).
- **Objective:** remove unwanted material and associated study records.
- **Preconditions / trigger:** own set in binder; Delete selected.
- **Main flow:** show confirmation → confirm → DELETE → cascade records → schedule material-file removal after transaction commit → refresh collection and clear related local data.
- **Alternatives:** cancel leaves data unchanged; legacy deletion updates browser collection.
- **Exceptions:** participant/stranger access rejected; deletion failure displayed without reporting success.
- **Postconditions / rules:** set gone; participants lose set and attached practice/challenges, while an exam plan may survive without that set; BR06/BR16.
- **Evidence:** binder page, `models.py`, `signals.py`; DELETE `/api/study-sets/{s}/`.

### UC11 — Practice a deck and rate recall

- **Actors:** owner or participant (primary), review/schedule service (supporting).
- **Objective:** perform active recall and preserve personal feedback.
- **Preconditions / trigger:** accessible set has flashcards; Review Flashcards.
- **Main flow:** load deck and own known IDs → view question → flip → rate Known/Learning → record snapshot review in open session → update schedule → display feedback and advance.
- **Alternatives:** previous/next or keyboard navigation; repeat ratings change latest-known state; local sets use browser persistence. Per-deck UI permits rating without first flipping.
- **Exceptions:** empty deck, missing card/access, failed progress load/save; no successful feedback advancement after save failure.
- **Postconditions / rules:** append review and update unique personal schedule; BR10/BR11/BR16.
- **Evidence:** flashcards page, `StudySetViewSet.flashcard_progress`, `FlashcardSchedule.apply_feedback`; GET/POST `/api/study-sets/{s}/flashcard-progress/`.

### UC12 — Complete today's review queue

- **Actors:** learner (primary), due-queue API/browser schedule (supporting).
- **Objective:** decide what needs attention today.
- **Preconditions / trigger:** authenticated; Review today from dashboard/plan.
- **Main flow:** fetch accessible cards with no personal schedule or due date ≤ today → merge local due cards → reveal first answer → rate → persist → remove it from current queue → continue until caught up.
- **Alternatives:** open source deck; no due cards shows caught-up state; learning card returns tomorrow rather than again in this queue.
- **Exceptions:** queue load error; feedback failure leaves card available and shows error.
- **Postconditions / rules:** rated cards rescheduled; completion count is current-page state, not a stored session-completion event; BR10/BR11.
- **Evidence:** `(dashboard)/review-today/page.tsx`, `review_today` action; GET `/api/study-sets/review-today/` and rating endpoint.

### UC13 — Configure and start a practice quiz

- **Actors:** learner (primary), question selection service (supporting).
- **Objective:** choose a suitable practice session.
- **Preconditions / trigger:** accessible set has questions; Start practice quiz.
- **Main flow:** choose format, offered length 5/10/15, difficulty → POST validated setup → rank bank by closest difficulty → use up to requested count → snapshot selected/transformed questions → store attempt reference → quiz page.
- **Alternatives:** API count 1–50; true/false statements derived from MCQs; mixed alternates formats where applicable; legacy quiz transforms local questions.
- **Exceptions:** empty matching bank, invalid setup, inaccessible set, network error; no start when no questions.
- **Postconditions / rules:** personal in-progress attempt with fixed items; actual question length may be shorter; BR08/BR16.
- **Evidence:** quiz/setup page, `QuizSetupSerializer`, `quiz_attempts` action; POST `/api/study-sets/{s}/quiz-attempts/`.

### UC14 — Answer, navigate, and resume a quiz

- **Actors:** attempt owner (primary), attempt API (supporting).
- **Objective:** retain work and complete practice without exposing the answer key early.
- **Preconditions / trigger:** own in-progress attempt; choose answer and navigate, or return to quiz.
- **Main flow:** load stored/specific attempt or latest → resume first unanswered item → choose option → POST answer when navigating → update client state → move to next/previous answered item.
- **Alternatives:** revise an answer before finishing; exit and return using saved reference/latest attempt; legacy answers stay in component memory until final result persistence.
- **Exceptions:** invalid item/index, completed attempt, another user's attempt, save/network error; error prevents successful navigation.
- **Postconditions / rules:** saved selected index, answered timestamp and supplied seconds; server response excludes correctness until finish; BR09.
- **Evidence:** `ApiQuiz.tsx`, `QuizAnswerSerializer`, `quiz_answer` and `quiz_attempt`; GET detail/latest, POST answer.

### UC15 — Finish quiz and review results

- **Actors:** attempt owner (primary), scoring service (supporting).
- **Objective:** understand performance and revisit mistakes.
- **Preconditions / trigger:** attempt in progress; finish after answers entered.
- **Main flow:** lock attempt → reject missing answers → compute correct/total and rounded percentage → mark completed/time → return answer key and explanations → results page → filter All/Missed/Correct.
- **Alternatives:** Practice Again goes to general quiz setup; review flashcards; challenge completion redirects to challenge result.
- **Exceptions:** incomplete or already completed attempt rejected; latest attempt is in progress → no result shown even if an older completed attempt exists; result-fetch failure currently collapses to no-result state.
- **Postconditions / rules:** completed snapshot is historical even if generated questions change; immutable through exposed answer API; BR09.
- **Evidence:** `QuizAttempt.finish`, `quiz_finish`, results page, `ApiQuiz.tsx`; POST finish, GET latest attempt.

### UC16 — Create, copy, or disable sharing code

- **Actors:** set owner (primary), future recipient (secondary).
- **Objective:** permit others to join while retaining editing control.
- **Preconditions / trigger:** API-backed owned set; sharing action on detail page.
- **Main flow:** fetch current code → create if absent → display grouped code → copy → owner communicates it outside application. Disable sets code to null.
- **Alternatives:** POST returns existing active code; clipboard fallback is manual selection; recreate after disable gets a new code.
- **Exceptions:** non-owner rejected; clipboard/network failure displayed; no application-delivered email/message exists.
- **Postconditions / rules:** active code or no future joins via old code; current membership unchanged; BR06/BR12/BR13.
- **Evidence:** detail page, `share_code` action; GET/POST/DELETE `/api/study-sets/{s}/share-code/`.

### UC17 — Join and practice a shared set

- **Actors:** recipient (primary), owner (secondary).
- **Objective:** reuse a friend's material with independent progress.
- **Preconditions / trigger:** signed in and received code; submit Join form.
- **Main flow:** normalize/validate code → find active set → create unique membership unless owner → return set ID → refresh collection → open shared set → use UC11–UC15.
- **Alternatives:** repeated join succeeds without duplicate; owner's own code opens owned set.
- **Exceptions:** invalid/disabled code gets validation error; guest must first authenticate; set later deleted becomes unavailable.
- **Postconditions / rules:** read/practice access without source-file download or mutations; progress remains private; BR06/BR12/BR13.
- **Evidence:** `(dashboard)/join/page.tsx`, `join` action, `StudySetParticipant`; POST `/api/study-sets/join/`.

### UC18 — Create a friend quiz challenge

- **Actors:** challenger (primary), opponent (secondary).
- **Objective:** invite a known set member to matching-question practice.
- **Preconditions / trigger:** accessible API set with questions and another eligible member; Send challenge.
- **Main flow:** choose set → fetch players → choose opponent/count → validate distinct membership and count → take first available questions in ID order → store JSON snapshots → show challenge in both players' lists.
- **Alternatives:** request more questions than available returns shorter snapshot; member may challenge owner or another member.
- **Exceptions:** self-challenge, unrelated player/set, empty bank, invalid count, API error; no eligible friend prompts sharing first.
- **Postconditions / rules:** challenge exists with both attempt links initially absent; no accept/decline step or external notification; BR14.
- **Evidence:** challenges page, `challenge_players`/`challenges`; GET players, POST `/api/study-sets/challenges/`.

### UC19 — Take challenge and compare results

- **Actors:** either player (primary), other player (secondary).
- **Objective:** complete the common question snapshot fairly enough for informal comparison.
- **Preconditions / trigger:** user belongs to challenge; Take/Continue challenge.
- **Main flow:** lock challenge → create own attempt from stored JSON if absent → return same own attempt on repeat start → use UC14/UC15 → view own score → wait → show other score and win/loss/tie after both finish.
- **Alternatives:** players finish in either order or different sessions; detail result is derived by finding ID in personal challenge list.
- **Exceptions:** unrelated user rejected; set deletion removes challenge; opponent never finishing leaves waiting state indefinitely; no expiry/cancellation.
- **Postconditions / rules:** one linked attempt per player field, completed comparison when both finish; BR09/BR14.
- **Evidence:** `challenge_start`, `serialize_challenge`, `ApiQuiz.tsx`, challenges result page; POST `/api/study-sets/challenges/{c}/start/`.

### UC20 — Request a rematch

- **Actors:** either completed-challenge player (primary), other player (secondary).
- **Objective:** repeat peer practice.
- **Preconditions / trigger:** both finished in result UI; Challenge again.
- **Main flow:** identify other player → create a new challenge with same set and previous actual count → navigate to new result/ready page → start through challenge list.
- **Alternatives:** any eligible user may create an independent challenge through UC18 without a historical rematch record.
- **Exceptions:** no current questions/access or network failure; error shown.
- **Postconditions / rules:** new independent snapshot, potentially from changed current content; no parent-rematch FK; BR14.
- **Evidence:** challenges/[id] page `retry`, POST challenge creation.

### UC21 — Create or maintain an exam plan

- **Actors:** learner (primary), plan API (supporting).
- **Objective:** link exam timing to material to cover.
- **Preconditions / trigger:** accessible account sets; create/edit/delete plan form.
- **Main flow:** enter title/date → select sets → validate date/access/nonempty selection → persist plan and M:N selection → refresh progress display. Edit uses PATCH; delete follows confirmation.
- **Alternatives:** include joined sets; today is valid; API accepts accessible sets without requiring cards, while UI offers only sets with cards.
- **Exceptions:** past date, no sets, inaccessible IDs, other user's plan, API failure; ownership isolation applies.
- **Postconditions / rules:** own plan created/updated/deleted; deleting plan does not delete sets/progress; BR15.
- **Evidence:** `exam_plans.py`, exam-plans page and API wrapper; `/api/exam-plans/` and detail.

### UC22 — Follow daily exam pacing

- **Actors:** learner (primary), derived progress calculation (supporting).
- **Objective:** understand daily new-card work before an exam.
- **Preconditions / trigger:** plan exists; open dashboard/plan list.
- **Main flow:** compute inclusive days left, unseen cards, cards first reviewed today, and scheduled due count → show capped daily goal/progress → Study cards → global Review Today → ratings contribute to subsequent plan calculation.
- **Alternatives:** expired plan shows passed date; dashboard chooses earliest plan with days left; overlapping plans share the same personal card history.
- **Exceptions:** plan loading error displayed; removed/inaccessible sets excluded from serialized selection/progress.
- **Postconditions / rules:** no new persisted daily tasks or plan completion status; goal does not guarantee full coverage due to cap; BR15.
- **Evidence:** `ExamPlanSerializer.get_daily_progress`, dashboard and exam-plans pages.

### UC23 — View account and collection overview

- **Actors:** learner (primary), current-user/collection services (supporting).
- **Objective:** confirm identity and choose the next study action.
- **Preconditions / trigger:** authenticated; Dashboard, Progress, or Profile navigation.
- **Main flow:** fetch identity/collection → show dashboard counts, recent sets, due count and next exam; Progress shows inventory totals; Profile shows username/email.
- **Alternatives:** empty collection directs creation; no upcoming plan invites planning.
- **Exceptions:** partial dashboard requests can show independent errors; Profile request errors are swallowed rather than explicitly displayed.
- **Postconditions / rules:** read-only view; counts include shared and local data, so “Sets created” wording on Progress is imprecise; BR01/BR16.
- **Evidence:** dashboard, progress, profile pages; GET `/api/users/me/`, collection/review/plan GETs.

### UC24 — Continue using legacy browser material

- **Actors:** learner (primary), browser storage (supporting).
- **Objective:** avoid losing previously browser-saved study work.
- **Preconditions / trigger:** earlier local sets exist for active username; open/edit/practice one.
- **Main flow:** load namespaced local collection → merge with account sets → edit text or `.txt`/`.md` → derive local cards/questions heuristically → save local ratings/schedules/latest result.
- **Alternatives:** delete local material; continue API-backed flows separately.
- **Exceptions:** invalid JSON falls back to empty state; changed card content invalidates local saved progress/schedule; clearing browser data loses local records.
- **Postconditions / rules:** data remains on this browser; no new-set local creation or automated server migration is evidenced in current editor; BR16.
- **Evidence:** `study-data.ts`, `useStudySets.ts`, `StudySetEditor.tsx`, local branches of quiz/flashcard/result/review pages.

### UC25 — Operate and inspect the development system

- **Actors:** operator/staff (primary), Docker/PostgreSQL/Django (supporting).
- **Objective:** initialize and demonstrate a working local application.
- **Preconditions / trigger:** tools and environment configuration available; start project or check availability.
- **Main flow:** copy templates without publishing values → configure backend provider if generation needed → Compose build/start → migrate → optionally create superuser → open app/health/admin.
- **Alternatives:** staff administers registered subjects and default identity models; health can respond even without exercising dependencies.
- **Exceptions:** DB startup ordering, unavailable engine, missing key, unapplied migration, or inaccessible media; health is not a dependency readiness guarantee.
- **Postconditions / rules:** development services initialized if operations succeed; production deployment remains separate work.
- **Evidence:** E1–E2, `subjects/admin.py`, `config/urls.py`.

## 5. Business Workflows

### W1 — First useful study session (priority journey)

1. Visitor registers; invalid credentials stay on registration with error.
2. Learner signs in; current-user check gates the dashboard.
3. Learner creates/selects a private subject.
4. Owner submits title, source and output choice; failed extraction creates no accepted set through this serializer flow.
5. Backend saves source and set with generation `pending`.
6. Frontend calls Gemini generation separately. Success changes status to `ready`; failure changes to `failed` and preserves source.
7. Learner flips/rates cards or starts a quiz. A first rating creates an event/session/schedule; first quiz creates attempt/items.
8. Learner sees personal feedback or completed quiz results and can return for review.

Decision points: account validity → own subject → readable source → valid generation → available output → practice choice. Important failure recovery: an AI outage should not require re-uploading saved notes. [UC01–UC07, UC11–UC15]

### W2 — Keep generated content aligned with source

Owner edits metadata and/or source → serializer validates combined material → notes/file submission marks `outdated` → prior activities remain usable in current code → owner explicitly generates → provider output validates → transactional replacement → `ready`. Generation failure produces `failed` while old generated rows remain until a successful replacement. Metadata-only edits keep status. An API-only output-flag change does not itself mark ready data outdated, an inconsistency to address. Regeneration deletes card schedules and sets historical question/card references to null while preserving snapshots. Existing challenge JSON stays fixed. [UC07–UC08; E5–E8]

### W3 — Personal scheduled review (priority return journey)

Dashboard counts queue → Review Today collects accessible unscheduled and due cards → show question → reveal answer → rate → atomic review event plus schedule update → remove rated card from today's loaded queue → repeat → caught up. `learning` schedules tomorrow; `known` increases intervals. Users may also rate repeatedly in a full deck, so the streak counts ratings rather than necessarily successful reviews on different days. There is no timer-triggered job or notification; due membership is calculated on request using backend local date. [UC11–UC12]

### W4 — Quiz completion and improvement (priority assessment journey)

Set → setup → bank selection/transformation → private attempt snapshots → select answer → persist before navigation → resume as needed → all answered? If no, reject finish; if yes, lock and score → completed answer key/explanations → filter mistakes → general retry or flashcards. API answers can be revised until completion; completed API attempts reject changes. The results screen asks for the latest attempt, so starting another attempt can hide an earlier completed result from that screen. [UC13–UC15]

### W5 — Shared resource to peer challenge

Owner creates/copies code → external human communication → recipient signs in and joins → both see same current set but independent practice → either selects another member and creates challenge → fixed question JSON saved → each starts own attempt at any time → first finisher sees own score and waits → second completion reveals both scores → UI derives winner/tie → optional new rematch challenge. Invalid/disabled codes prevent new joins; disabling later does not undo membership. There is no invitation acceptance state, relationship approval, live synchronization, message delivery, or ranking table. [UC16–UC20]

### W6 — Exam-driven pacing

Learner selects accessible card sets and exam date → private plan saved → backend derives new-card target and due count → dashboard highlights earliest active exam → learner enters global review queue → first-ever card reviews contribute to plan's daily progress → subsequent request recalculates. If date passes, days left and target become zero. Updating/deleting plan changes planning context, not learning records. Selecting Study cards does not restrict the queue to that plan's sets. [UC21–UC22]

The implemented calculation uses `days_left = (exam_date - today).days + 1`, so exam day counts as one remaining day. For positive days left, `daily_goal = min(10, ceil((unseen_cards + first_reviewed_today) / days_left))`; otherwise the goal is zero. `new_cards_today` is the smaller of first-reviewed-today and the goal. First-reviewed-today counts distinct surviving cards whose earliest personal review was today, regardless of known/learning feedback or when the plan was created. Scheduled due count is separate from new-card goal; displayed new-card progress is capped and can hide work beyond the goal. [E7]

### W7 — Material removal and downstream effects

Owner confirms binder deletion → API owner filter → set deletion cascades to source, generated content, memberships, attempts, sessions, schedules, challenges and plan join rows → transaction commits → original files deleted by signal callback. The plan itself survives even if all its selected sets disappear. Subject deletion through REST/admin similarly cascades through its sets. No trash, undo, archival, or ownership transfer is present. [UC04, UC10; E5–E8]

### State transition reference

| Object | Actual states / transitions | Distinguish from inferred states |
|---|---|---|
| StudySet generation | Initial `pending`; successful generation → `ready`; expected generation failures → `failed`; notes/file update → `outdated`; failed/outdated → ready or failed on retry | No persisted `generating` status or job identifier; frontend busy phase is transient |
| StudyMaterial | Model supports `pending`, `ready`, `failed`; pasted material save sets ready; API extracts files before accepting creation and stores them ready | File model default pending does not mean a worker processes it later |
| QuizAttempt | `in_progress` → `completed` with timestamp and totals | Exit is not cancellation; no persisted abandoned/expired state |
| Flashcard feedback/schedule | Event `known`/`learning`; latest event yields known membership; schedule due date/streak updates | “Unseen”, “due”, “not due” are derived views; “learned” is self-report, not demonstrated mastery |
| Review session | Created with open completion timestamp; subsequent ratings reuse open session | No exposed finish operation currently sets completion time |
| Challenge | Player links absent → own in-progress → own completed; both completed → comparison visible | Ready/waiting/won/lost/tied are derived, not stored challenge status values |
| Share access | Code null ↔ active code; no membership → joined | Code disabled is independent of existing membership |
| ExamPlan | Created/edited/deleted; active versus passed derived from date | No planned/in-progress/completed status field or daily assignment entity |

## 6. Agile Product Requirements

**All artifacts in this section are reconstructed or proposed from source.** No evidence establishes original Product Owner decisions, Sprint commitments, estimates, team roles, velocity, or ceremonies. IDs below are new documentation identifiers.

### Reconstructed epics and stories

| Epic | Story (required persona/action/benefit form) | Acceptance criteria (Given–When–Then) | Dependencies / status |
|---|---|---|---|
| EP1 Personal access | US01: As a visitor, I want to create an account, so that I can keep my study work separate. | Given unused valid details, when I register with an 8+ character password, then an account is created without returning its password. Duplicate username/short password is rejected. | None; implemented |
| EP1 | US02: As a learner, I want to sign in and retain my intended destination, so that I can continue my study task. | Given valid credentials and a safe local next path, when I sign in, then tokens are stored per remember choice and the protected destination is checked against my identity. | US01; implemented |
| EP1 | US03: As a learner, I want my session to refresh or end clearly, so that I understand whether work is authorized. | Given expired access and valid refresh, when a protected JSON request fails with 401, then renewal and one retry occur; invalid refresh ends local access. | US02; implemented |
| EP2 Material organization | US04: As a learner, I want private subjects, so that I can organize material by course area. | Given my account, when I add a valid subject, then it belongs to me; another learner cannot access it through the subject API. | US02; implemented; uniqueness handling needs review |
| EP2 | US05: As an owner, I want to save notes with a document, so that I can build activities from my source material. | Given my subject and readable content within limits, when I save, then source persists before generation; unsupported/textless files are rejected. | US04; implemented |
| EP2 | US06: As a learner, I want to search and filter my collection, so that I can find a relevant set quickly. | Given owned/joined/local sets, when I search/filter/sort, then the binder shows matching sets and a useful empty state if none match. | US05 or joined/local material; implemented |
| EP2 | US07: As an owner, I want to update, retrieve, or delete my material, so that I can keep my collection useful. | Given an owned set, when I edit source, then it becomes outdated; when I confirm deletion, its data is removed; participants cannot perform these mutations or original downloads. | US05; implemented |
| EP3 Assisted activity creation | US08: As an owner, I want activities generated from saved text, so that I can begin practice with less preparation. | Given configured provider and valid saved text, when generation succeeds, then requested card/question limits and answer schema are validated before replacement. | US05; implemented |
| EP3 | US09: As an owner, I want to retry failed generation, so that I can recover without re-uploading notes. | Given a failed/outdated set, when I retry and receive valid output, then status becomes ready; a failed retry preserves source and reports failure. | US08; implemented |
| EP4 Recall and review | US10: As a learner, I want to flip cards and rate recall, so that I can record what needs more practice. | Given accessible flashcards, when I submit known/learning, then only my review and schedule change and feedback appears after successful save. | US08; implemented |
| EP4 | US11: As a learner, I want a daily review queue, so that I know what to revisit. | Given unseen/due/not-due cards, when I open Review Today, then only unseen/due accessible cards appear; known/learning applies documented intervals. | US10; implemented |
| EP5 Practice and feedback | US12: As a learner, I want to configure a quiz, so that I can fit practice to available time and preferred format. | Given a question bank, when I choose valid count/format/difficulty, then a private snapshot attempt uses available closest questions, possibly fewer than requested. | US08; implemented |
| EP5 | US13: As a learner, I want to resume saved answers, so that interruptions do not lose API-backed work. | Given an in-progress own attempt, when I return, then saved choices load; correctness is withheld and another learner cannot retrieve my attempt. | US12; implemented |
| EP5 | US14: As a learner, I want scores and explanations after completion, so that I can focus on mistakes. | Given every item answered, when I finish, then score and explanations appear; incomplete finish and completed-attempt changes are rejected. | US13; implemented |
| EP6 Peer learning | US15: As an owner, I want a sharing code, so that classmates can reuse my set while I retain control. | Given my API set, when a classmate joins with an active code, then they gain read/practice access; disabling code stops new joins only. | US05, US02; implemented |
| EP6 | US16: As a participant, I want independent progress on shared material, so that my practice stays private. | Given two members of one set, when one rates or answers, then the other's known state and attempts do not change. | US10, US13, US15; implemented |
| EP6 | US17: As a learner, I want to challenge another set member, so that we can compare practice from matching questions. | Given distinct eligible members and a nonempty bank, when a challenge is created and both start, then they receive the same saved question content; other score is hidden until both finish. | US12, US15; implemented |
| EP6 | US18: As a player, I want a rematch, so that I can repeat peer practice. | Given both players finished, when I choose Challenge again, then a new challenge is created from the current set bank with the previous actual count. | US17; implemented |
| EP7 Exam pacing | US19: As a learner, I want an exam plan with selected sets, so that I can organize preparation before a deadline. | Given accessible sets and today/future date, when I save/edit a plan, then it remains private and rejects inaccessible IDs or an empty selection. | US05/US15; implemented |
| EP7 | US20: As a learner, I want a daily new-card target, so that I can pace coverage. | Given an active plan, when progress loads, then inclusive days, capped new-card goal, first reviews today and due cards are calculated from my data. | US10, US19; implemented |
| EP8 Compatibility | US21: As a returning learner, I want browser-saved sets to remain usable, so that existing practice work stays accessible. | Given local sets for my active username, when I open the binder, then they appear alongside account sets and keep local persistence boundaries. | US02; implemented |
| EP9 Evidence and trust | US22: As a learner, I want meaningful progress history, so that I can see learning changes over time. | Given multiple completed practices, when I open a proposed history view, then comparable records and provenance are displayed without labeling self-rating as objective mastery. | US10/US14 + new reporting; proposed |
| EP9 | US23: As an operator, I want consent-aware product events, so that I can evaluate adoption and failure points. | Given an approved event schema, when a committed action succeeds, then one deduplicated metadata event is recorded without notes, credentials, sharing codes or answer text. | Instrumentation/storage/consent design; proposed |
| EP9 | US24: As an owner, I want membership controls, so that I can end a participant's future access deliberately. | Given an existing membership, when I revoke it in a proposed flow, then later access is denied and implications for challenges/plans are defined and communicated. | US15 + new policy/API/UI/tests; proposed |

### Useful child-story decomposition

- US05.1 Validate metadata/ownership; US05.2 paste and combine notes; US05.3 extract supported files; US05.4 persist material and display saved state. Each is a proposed decomposition of existing work, not a historical task list.
- US08.1 provider configuration and timeout; US08.2 structured output validation; US08.3 transactional replacement; US08.4 failed/retry experience.
- US13.1 start/resume reference; US13.2 save answer; US13.3 privacy and answer-key withholding; US14.1 finish/scoring; US14.2 explanation filters.
- US17.1 eligible-player selection; US17.2 immutable challenge JSON; US17.3 idempotent per-player start; US17.4 score gating; US18.1 new rematch creation.
- US20.1 inclusive date calculation; US20.2 first-review/unseen counting; US20.3 capped goal display; proposed US20.4 plan-specific review queue and feasibility warning.
- Proposed US23.1 event taxonomy; US23.2 server instrumentation; US23.3 frontend journey events; US23.4 cohort reporting; US23.5 privacy/retention and instrumentation checks.

### Suggested MVP and backlog order

**Proposed demonstration MVP:** US01–US05, US07–US14, plus a simple dashboard/binder and the existing isolation rules. Demonstrate registration → own subject → save readable material → generate → rate flashcards → complete quiz → read explanations → return to due review. Generation must have an understandable failure path and preserved source. Basic findability from US06 is desirable. Legacy compatibility is a constraint if existing browser users must be supported, rather than a core acquisition feature.

**Follow-on increments:** sharing/privacy (US15–US16), then challenges/rematch (US17–US18), exam pacing (US19–US20), then reporting and product instrumentation. These increments are prioritization proposals even though much is already coded. Existing implementation breadth should not be mistaken for evidence that users need every feature.

**Proposed next backlog:** P0 verify runtime/migrations and privacy/security regressions; P1 fix misleading quiz timing/results and generation consistency; P1 improve recovery and error visibility; P2 richer learning history and event collection; P2 plan-specific review/coverage feasibility; P2 membership control. No story points, delivery dates, or velocity are inferred.

**Proposed Definition of Done:** accepted Given–When–Then behavior; correct role isolation; relevant backend regressions and frontend type/build checks; manual owner/participant walkthrough; meaningful empty/error/loading states; migration/configuration changes documented; no secrets/content leakage. For Scrum reporting, treat backlog ordering, review notes, Sprint plans and retrospectives as artifacts to create prospectively. Git merge events alone cannot reconstruct them.

## 7. User Experience and Product Design

### Existing screen and navigation inventory

Route groups in parentheses organize files without appearing in URLs. Below, page paths are relative to `frontend/src/app/`.

| URL | Source route | Purpose / principal interactions |
|---|---|---|
| `/` | `page.tsx` | Redirect to `/login` |
| `/login` | `(auth)/login/page.tsx` | Username/password, visibility toggle, remember choice, next destination, registration link |
| `/register` | `(auth)/register/page.tsx` | Username/email/password creation, link back to login |
| `/dashboard` | `(dashboard)/dashboard/page.tsx` | Collection/question counts, due review, next active exam, first three loaded sets, create action |
| `/study-sets` | `(dashboard)/study-sets/page.tsx` | Binder, query/subject/sort controls, shared attribution, status badges, confirmed deletion, join/create links |
| `/study-sets/new` | `(dashboard)/study-sets/new/page.tsx` | Reusable StudySetEditor: metadata, inline subject, notes/file, outputs, save/generate |
| `/study-sets/{id}` | `(dashboard)/study-sets/[id]/page.tsx` | Metadata/counts, owner sharing/generation/edit/download, quiz/card/challenge actions |
| `/study-sets/{id}/edit` | `(dashboard)/study-sets/[id]/edit/page.tsx` | Owner/API or local legacy editing; participant access denial |
| `/study-sets/{id}/flashcards` | `(dashboard)/study-sets/[id]/flashcards/page.tsx` | Card flip, rating, keyboard navigation, self-reported known count |
| `/study-sets/{id}/quiz/setup` | `(dashboard)/study-sets/[id]/quiz/setup/page.tsx` | Format, 5/10/15 length and difficulty preference |
| `/study-sets/{id}/quiz` | `(dashboard)/study-sets/[id]/quiz/page.tsx` | API Quiz component or local compatibility quiz; options, navigation, timer, exit |
| `/study-sets/{id}/results` | `(dashboard)/study-sets/[id]/results/page.tsx` | Latest attempt score, correctness filters, explanations, general retry, flashcards |
| `/review-today` | `(dashboard)/review-today/page.tsx` | Combined due/unscheduled API and browser card queue |
| `/join` | `(dashboard)/join/page.tsx` | Code entry, validation, join and set redirect |
| `/challenges` | `(dashboard)/challenges/page.tsx` | Select eligible set/member/count; list own challenges; start/continue/wait/result |
| `/challenges/{id}` | `(dashboard)/challenges/[id]/page.tsx` | Derived result/waiting state, both scores when permitted, rematch |
| `/exam-plans` | `(dashboard)/exam-plans/page.tsx` | Create/edit/delete plans, custom calendar, set selection, daily target display |
| `/progress` | `(dashboard)/progress/page.tsx` | Collection inventory totals; no historical score graph |
| `/profile` | `(dashboard)/profile/page.tsx` | Read-only account username/email |
| `/subjects` | `(dashboard)/subjects/page.tsx` | SubjectList creation/listing; route exists but absent from current main sidebar |

`ClassroomShell.tsx` supplies the shared sidebar, topbar search, identity, sign out, and mobile drawer. Sidebar destinations are Dashboard, My Study Sets, Exam Plans, Progress, Challenges and Profile, plus New Study Set. Review Today is linked from dashboard/plans; Join is exposed through the collection; subject creation is embedded in the editor. API set IDs normalize to internal `api-{number}` while canonical URLs use numeric IDs; older `api:`/`api-` paths are normalized. This is compatibility routing, not distinct duplicate resources. [E9–E11]

### Interaction states

| Context | Validation/loading | Empty/success/error |
|---|---|---|
| Authentication | Required fields, email input, password minLength; signing in/creating state | API errors use alerts; registration success navigates to login without dedicated success page |
| Shell | Session checking gates children | Network session check offers retry; expired auth redirects with next path |
| Editor | Required title/source/subject/output; server file/text checks; saving/generating phases | Save/generation flow returns to detail; generation failure preserves material; save errors displayed |
| Binder/dashboard | Collection loading; request-specific errors | First-set prompts; empty filters; generation state badges; delete confirmation and error |
| Flashcards | Progress loading; feedback save is guarded; empty-deck state | Animated saved feedback; known count; save errors; screen-reader status and reduced-motion path |
| Review Today | Queue loading; answer reveal before rating; saving disables controls | Caught up state; local cards may still be usable after server load failure; explicit feedback errors |
| Quiz | Attempt loading/resume; no active quiz offers setup; answer required before progression | Saving errors remain visible; completed/incomplete API validation; current question dots |
| Results | Loading then latest completed result | All/Missed/Correct empty filters; no result prompt; request errors currently indistinguishable from no result |
| Sharing/join | Busy state, normalization, validity checks | Copied feedback; manual-copy error; invalid/disabled code; join redirect |
| Challenges | Loading list/players; busy creation/start | No quiz sets, no joined friends, no challenges, waiting-for-opponent; errors and gated score display |
| Exam plans | Title/date/selection required; saving/loading states | No eligible sets, no plans, past-date label, progressbar, confirmed delete and errors |
| Profile/Subjects | Limited request-state feedback | Profile silently ignores read failures; SubjectList treats load failure as empty and lacks a caught creation-error state |

### Needs and storyboard opportunities

The following are **proposed research/storyboard scenarios**, not interviews or observed behavior:

| Need / pain hypothesis | Existing solution | Before → after storyboard |
|---|---|---|
| “I spend study time preparing cards” | Source upload/paste plus generation | Learner manually rewrites notes → saves readable notes → checks generated output → begins recall |
| “I forget what to revisit” | Due queue and fixed intervals | Learner chooses a chapter at random → dashboard shows due cards → rates recall → returns later |
| “I do not understand my mistakes” | Post-completion explanations and filters | Learner sees only an answer count elsewhere → completes snapshot quiz → inspects missed answers → reviews cards |
| “I want classmates' material without mixing progress” | Shared set plus per-user attempts/ratings | Friends duplicate files/results → owner shares code → recipient practices independently |
| “I want peer motivation without scheduling a live session” | Asynchronous challenge | Friends cannot meet simultaneously → accept participation by starting at separate times → compare after both finish |
| “The exam date is approaching but study feels unbounded” | Selected sets and new-card goal | Learner sees a large deck → creates plan → sees daily target → studies and checks remaining coverage |

The “accept participation” storyboard wording describes starting, not an implemented invitation-acceptance API. Potential research should test whether the colorful theme and custom controls aid focus, whether output quality builds trust, whether learners understand a capped goal, and whether shared-source visibility matches expectations.

Accessibility evidence includes labels and alert/status roles, keyboard flashcard controls, custom-select listbox/option semantics, mobile drawer Escape/focus handling, native deletion dialog, custom calendar keyboard/focus logic, and reduced-motion handling. This is not a completed accessibility audit: contrast, zoom, full keyboard paths, touch targets, screen-reader behavior and calendar usability still need live verification. CSS provides responsive breakpoints and classroom styling; no screenshot-based assessment was performed.

## 8. Data Model

### Main entities and attributes

Unless stated otherwise, application entities use implicit `BigAutoField` IDs. User is Django's built-in auth model, not a custom users table declared in this app. The following describes source/migration schema, not a queried live database.

| Entity / expected table | Important attributes | Ownership, relationships, constraints |
|---|---|---|
| User / `auth_user` | Standard ID, username, email, hashed password, staff/active/superuser flags, join/login timestamps | Unique standard username; email is required at registration but no unique-email or university-domain policy here |
| Subject / `subjects_subject` | name(120), color(20), created_at | User 1:N Subject; unique `(owner,name)`; owner cascade |
| StudySet / `study_sets_studyset` | title(200), topic(120), course_code(40), generation flags/status/error(255), nullable unique share_code(12), created/updated | User owner 1:N; Subject 1:N; owner-subject consistency validated in Python; membership M:N to User |
| StudySetParticipant / `study_sets_studysetparticipant` | study_set, user, joined_at | Explicit membership bridge, unique `(study_set,user)`; both FKs cascade |
| StudyMaterial / `study_sets_studymaterial` | title(200), kind, content, file path, extracted_text, status, error_message, timestamps | StudySet 1:N; file stored outside database; text/file mutual rules in model validation |
| Flashcard / `study_sets_flashcard` | front, back, origin manual/ai, timestamps | StudySet 1:N; optional source_material FK with SET_NULL; same-set check |
| Question / `study_sets_question` | prompt, type, difficulty(1–3), options JSON, correct_index, explanation, origin, timestamps | StudySet 1:N; optional source_material SET_NULL; options/index/type checks |
| QuizAttempt / `study_sets_quizattempt` | requested_format/count/difficulty, status, correct_count, total_count, started/completed | User 1:N and StudySet 1:N; completed requires timestamp, total consistency; rounded score property not stored |
| QuizAttemptQuestion / `study_sets_quizattemptquestion` | position, copied prompt/type/difficulty/options/key/explanation, selected_index, is_correct, seconds_spent, answered_at | Attempt 1:N with unique `(attempt,position)`; optional Question SET_NULL; independent historical content snapshot |
| QuizChallenge / `study_sets_quizchallenge` | questions JSON snapshot, created_at | StudySet 1:N; challenger/opponent User FKs; nullable OneToOne links to each player's attempt, SET_NULL; distinct players/access checked in model/API |
| FlashcardReviewSession / `study_sets_flashcardreviewsession` | started_at, nullable completed_at | User 1:N and StudySet 1:N; API reuses open session; no current completion action |
| FlashcardReview / `study_sets_flashcardreview` | copied front/back, feedback, reviewed_at | Session 1:N; optional Flashcard SET_NULL; same-set validation; append-only through rating API |
| FlashcardSchedule / `study_sets_flashcardschedule` | due_on, known_streak | User/Card bridge unique `(user,flashcard)`; both cascade; next review state rather than review history |
| ExamPlan / `study_sets_examplan` | title(120), exam_date, created_at | User owner 1:N; M:N StudySet via Django-generated `study_sets_examplan_study_sets` join table |

The generated exam-plan bridge has its own ID, plan FK, study-set FK and unique pair. A plan may use several sets; a set may be included in several users' plans. Nonempty selection is an API rule, not a DB requirement: deleting a selected set can leave an empty plan. The material model allows multiple rows of each kind; the serializer/editor normally maintains one pasted-text and one uploaded-file material, without a database uniqueness constraint for that arrangement. Generated rows currently do not populate per-material provenance despite optional `source_material` fields. [E5–E8]

### ERD reference

```mermaid
erDiagram
  USER ||--o{ SUBJECT : owns
  USER ||--o{ STUDY_SET : owns
  SUBJECT ||--o{ STUDY_SET : groups
  USER ||--o{ SET_PARTICIPANT : joins
  STUDY_SET ||--o{ SET_PARTICIPANT : has
  STUDY_SET ||--o{ MATERIAL : contains
  STUDY_SET ||--o{ FLASHCARD : contains
  STUDY_SET ||--o{ QUESTION : contains
  MATERIAL o|--o{ FLASHCARD : optional_source
  MATERIAL o|--o{ QUESTION : optional_source
  USER ||--o{ QUIZ_ATTEMPT : takes
  STUDY_SET ||--o{ QUIZ_ATTEMPT : supports
  QUIZ_ATTEMPT ||--o{ ATTEMPT_ITEM : snapshots
  QUESTION o|--o{ ATTEMPT_ITEM : optional_origin
  STUDY_SET ||--o{ QUIZ_CHALLENGE : supports
  USER ||--o{ QUIZ_CHALLENGE : challenger
  USER ||--o{ QUIZ_CHALLENGE : opponent
  QUIZ_ATTEMPT o|--o| QUIZ_CHALLENGE : challenger_attempt
  QUIZ_ATTEMPT o|--o| QUIZ_CHALLENGE : opponent_attempt
  USER ||--o{ REVIEW_SESSION : practices
  STUDY_SET ||--o{ REVIEW_SESSION : supports
  REVIEW_SESSION ||--o{ REVIEW : records
  FLASHCARD o|--o{ REVIEW : optional_origin
  USER ||--o{ SCHEDULE : has
  FLASHCARD ||--o{ SCHEDULE : scheduled_for
  USER ||--o{ EXAM_PLAN : owns
  EXAM_PLAN ||--o{ PLAN_SET : selects
  STUDY_SET ||--o{ PLAN_SET : selected_by
```

The two attempt-to-challenge OneToOne relationships are separate fields, each unique independently. The intended pairing correctness is enforced by model validation; the schema does not provide one combined uniqueness rule spanning both fields. Optional historical origins stay nullable after regeneration. Abstract `ValidatedModel` and `GeneratedContent` are not separate tables. Django admin/auth/session/content-type support adds framework tables outside this business ERD.

### Constraints, lifecycle, and indexes

- `ValidatedModel.save()` invokes `full_clean()` for many study entities. Cross-entity checks are application validation, not cross-table SQL CHECK constraints; bulk SQL or other write paths may bypass them.
- Questions need at least two nonblank string options, valid key index, and exact `["True", "False"]` for true/false. Gemini output validation is stricter: exactly four distinct nonempty MCQ answers. Standard generation sets balanced difficulty and AI origin.
- Attempt item save derives correctness and the first answered timestamp. Finalization validates counts/timing and calculates score; API additionally requires no unanswered items. Model finish alone is not identical to the endpoint policy.
- Owner/subject/user/set cascade chains remove dependent data. Card/question removal nulls snapshot origins; card deletion removes schedules. Study-material deletion nulls optional generated provenance and queues original-file deletion on commit.
- Indexes support owner/recent sets; set/type/difficulty questions; recent set attempts/sessions; session/review time; and user/due schedules. Lists remain unpaginated in current DRF settings even though an unused shared pagination class exists.
- Dates use backend `Asia/Ho_Chi_Minh` timezone with timezone-aware datetimes. Browser-local scheduling/calendar dates can differ for users in another timezone.

### Schema evolution evidence

| Migration | Change |
|---|---|
| Subject `0001_initial` | Owner-linked subjects and unique owner/name |
| Study sets `0001_initial` | Sets, source, generated material, attempts/items and review sessions/events |
| `0002_generation_fields` | Output flags, generation status/error |
| `0003_study_set_sharing` | Memberships and temporary share-token field; adds per-user attempt/session ownership, backfilling existing records from set owners before making FKs nonnullable |
| `0004_share_codes` | Replaces old token scheme with unique human-entry codes; old active tokens receive codes; removes token column |
| `0005_quiz_challenge` | Challenge snapshots and linked per-player attempts |
| `0006_flashcard_schedule` | Unique user/card schedule with due index; backfills from each latest surviving card review, assigning known +3 days or learning +1 day |
| `0007_exam_plan` | Private exam plans with selected-set M:N |

Migration backfill gives known streak one from latest feedback; it does not reconstruct a full historical streak. Applied migration state and actual production data volumes are unknown.

## 9. System Architecture

### Stack and component boundaries

| Layer | Source-backed technology / responsibility |
|---|---|
| Browser UI | Next.js 15.1.6 App Router, React/React DOM 19.0.0, TypeScript strict mode; CSS classroom theme; state/hooks and browser storage |
| Frontend server | Node 22 Alpine image runs Next development server; routes/layout shell; no frontend API route proxy or middleware auth layer found |
| API | Python 3.12 slim image, Django 5.1.6, DRF 3.15.2; feature apps `users`, `subjects`, `study_sets` |
| Identity | SimpleJWT 5.4.0; Django built-in User; JWT bearer API and standard Django admin session authentication |
| Data | PostgreSQL 16 Alpine via psycopg; Django ORM and migrations |
| Documents | Local media volume, pypdf, python-pptx; UTF-8 BOM-aware text/Markdown reads |
| AI | `google-genai` client with Pydantic structured output validation; backend-only key and configurable model |
| Development deployment | Docker Compose database/API/frontend with mounted source and named persistent volumes |

Dependency declarations also include CORS middleware and dotenv; some libraries use version ranges rather than exact pins. Frontend has an installed lockfile in the workspace, but Docker uses `npm install`, not `npm ci`. The declared `lint` script is `next lint`; no dedicated ESLint dependency/configuration was found in the application manifest. Its usability was not tested. [E1–E2]

```mermaid
flowchart LR
  B[Browser: React UI] -->|JSON or multipart, JWT| A[Django REST API :8000]
  N[Next.js server :3000] -->|Pages and client assets| B
  B <-->|Legacy sets, results, schedules, tokens| L[Browser local/session storage]
  A <-->|Django ORM| D[(PostgreSQL :5432)]
  A <-->|Uploaded original files| M[Backend media volume]
  A -->|Extracted source, backend credential| G[Gemini API]
  G -->|Structured activities| A
  O[Operator / staff] -->|Initialize / admin| A
```

The browser calls the backend URL directly using `NEXT_PUBLIC_API_URL`, defaulting to the local API URL. This is not server-to-server Next API proxy traffic. Frontend code centralizes API calls in `src/lib/api/`; JSON requests use `apiFetch`, while original download has its own authenticated binary fetch. Custom browser events request local/API collection refreshes; these are UI synchronization, not analytical telemetry. [E9–E10]

### Authentication, API and integration mechanics

1. Registration delegates password hashing to `create_user` and never serializes password back.
2. Login returns access/refresh JWTs. Remember-me selects localStorage; otherwise sessionStorage. Both are JavaScript-accessible.
3. Shell calls `/users/me/` before rendering dashboard children and retains safe local navigation intent.
4. The API enforces authentication and resource relationships independently of hidden frontend controls.
5. JSON 401s trigger a shared in-flight refresh promise and one retry; invalid session clears stored credentials. No custom JWT lifetime, blacklist, token rotation, or server logout is configured.
6. Study CRUD accepts JSON/form/multipart. Extraction occurs during validation, before accepted save; file storage is through Django's FileField.
7. Generation is a synchronous backend network request with 45-second client timeout. `GEMINI_MODEL` has a literal configured fallback in code; this establishes configuration intent only, not current provider support. The source is sent as notes with instructions to treat notes as data.
8. Pydantic parses provider output; explicit validation rejects invalid activities; DB lock/replacement is only around persistence after the provider response.

No queue worker, scheduler, cache server, WebSocket, email service, OCR engine, analytics vendor, payment service, object store integration, or external learning-management-system integration is configured in the inspected application. Package capabilities should not be mistaken for wired integrations.

The UI also requests Google Fonts through CSS imports in `frontend/src/app/globals.css` (DM Mono, Manrope, Nunito and Fredoka). This is an external typography dependency rather than a business API integration; fallback fonts remain relevant when that request is unavailable. The local favicon is `frontend/src/app/icon.svg`, and `frontend/public/` contains a tracked placeholder rather than a product asset library.

### Development deployment and configuration

Compose exposes frontend 3000, backend 8000 and PostgreSQL 5432. Source directories are bind-mounted. Named volumes persist PostgreSQL data, backend media and frontend node_modules. Services use `depends_on` ordering but no DB healthcheck/readiness wait or migration startup command. Backend runs Django `runserver`; frontend runs `npm run dev`. ASGI/WSGI modules exist as Django entry points; no production process manager, reverse proxy, TLS endpoint or production deployment manifest is evidenced.

Configuration variable names, without values: `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT`, `CORS_ALLOWED_ORIGINS`, `GEMINI_API_KEY`, `GEMINI_MODEL`, `NEXT_PUBLIC_API_URL`. Compose reads backend/frontend `.env` files; templates exist in both areas plus a root template. `.gitignore` excludes real environment files, local connector configuration, uploaded media, build/dependency directories and Python artifacts. No secret values are necessary for architecture diagrams.

### Sequence reference: generation and practice

```mermaid
sequenceDiagram
  actor Learner
  participant UI as Browser
  participant API as Django API
  participant DB as PostgreSQL/media
  participant AI as Gemini
  Learner->>UI: Save title, subject, notes/file
  UI->>API: POST study-sets (multipart, JWT)
  API->>API: Validate ownership and extract text
  API->>DB: Save set and materials
  API-->>UI: Saved pending set
  UI->>API: POST generate
  API->>AI: Request structured activities from source
  alt Valid provider response
    AI-->>API: Cards and MCQs
    API->>DB: Lock and replace activities, mark ready
    API-->>UI: Ready set
  else Expected provider/configuration/output failure
    API->>DB: Mark failed, preserve saved source
    API-->>UI: 502 with safe error
  end
  Learner->>UI: Start configured quiz
  UI->>API: POST quiz-attempts
  API->>DB: Save own attempt and question snapshots
  API-->>UI: Questions without key/explanations
  loop Answer and navigate
    UI->>API: POST answer
    API->>DB: Save own item selection
  end
  UI->>API: POST finish
  API->>DB: Lock, verify all answered, score, complete
  API-->>UI: Score, key and explanations
```

Activity diagrams can use W1–W7 decision points; state diagrams should use actual versus derived states from section 5. Component diagrams should separate routing/layout, editor, quiz/review, API wrapper/token storage, viewsets/serializers, extraction/generation, ORM and external provider. No live real-time challenge channel should be drawn.

## 10. Product Analytics and Measuring Success

### Existing measurement mechanisms

**Verified:** the app stores operational learning records: set/material timestamps; generation status/error; join timestamps; attempt start/completion, totals and selected answers; item answered_at and client-supplied seconds; review events/feedback; user/card due state; challenge snapshots/links; and exam dates/selections. The dashboard and plan API calculate derived quantities from these records. The Progress page counts collection items only. Django User includes framework login fields, but their existence does not prove JWT sign-ins are being recorded as a complete analytical login stream. [E3, E5, E7, E9, E11]

**Not found:** dedicated product analytics SDK, event collector, tracking endpoint, warehouse/dashboard, A/B allocation, session replay, cohort reporting, acquisition attribution, demand research data, or observed success baselines. `studybuddy:sets` and `studybuddy:api-sets` are local UI events, not durable telemetry. Logs from framework/dev servers do not constitute an implemented product analytics program.

Existing data can support some retrospective SQL/ORM analysis, but deletion cascades remove history, local-only activity never reaches the server, errors often have no event timestamp, and generation state overwrites earlier attempts. No user counts, conversion rates, study outcome improvements or satisfaction scores can be claimed from the repository.

### Analytical questions and proposed metrics

All metrics below are **proposals**, unless noted as a currently visible operational count. Baseline values and success thresholds remain unknown and must be agreed before experiments.

| Feature | Analytical question | Metric definition / present limitations |
|---|---|---|
| Onboarding | Do new accounts reach useful practice? | Activation = registered users completing first API quiz or first rated card within 24 hours / new registrants with a full 24-hour observation window; identity dates and practice records partly support this |
| Material creation | Can learners get readable material into a set? | Accepted-source conversion = successful first source save / distinct users starting editor; editor starts and rejected submissions need events |
| AI generation | How often and how quickly does saved source become useful? | Ready rate = successful generation runs / completed generation runs; p50/p95 latency per run; needs run events because current status is overwritten |
| Findability | Can users retrieve the set they need? | Search-to-open rate, no-result rate and task completion time; search/open events absent |
| Flashcards | Does feedback lead to repeat study? | Weekly distinct raters; known fraction among latest rated extant cards per user; confidence/self-report only, not objective mastery |
| Review Today | Does the queue reduce planning effort? | Due-card clearance = distinct due-at-start cards rated that day / due-at-start cards; needs queue snapshot/date and card-level deduplication |
| Quizzes | Do users finish practice? | Completion = completed attempts / attempts started in same cohort after an adequate completion window; separate challenge and ordinary attempts |
| Explanations | Does result review support improvement? | Result-view/missed-filter use; next comparable assessment change; navigation events and controlled comparable questions needed |
| Sharing | Do shared resources activate peers? | Join-to-practice = joiners rating or finishing a quiz within seven days / joiners with seven-day observation window; share-code create/copy events needed for earlier funnel steps |
| Challenges | Does peer practice add participation? | Two-player completion rate per challenge after seven days; challenger/opponent start rate; rematch rate requires linkage or explicit rematch event |
| Exam plans | Does pacing translate into coverage? | Plan adoption; distinct first-reviewed selected cards / selected-card snapshot; daily goal attainment; no frozen plan content/goal history currently |
| Retention | Do activated learners return? | D1/D7/D30 meaningful-learning retention by activation cohort: users with rating or completed quiz in defined return window / eligible activated cohort |
| Outcomes | Does the product improve recall? | Delayed comparable knowledge-check change and study preparation time under an agreed protocol; not inferable from self-ratings or repeated familiar questions |

**Proposed north-star candidate:** weekly learners completing at least one meaningful learning action (one completed quiz or a defined minimum distinct-card review activity). Agree the threshold and deduplicate identities before adopting it. Supporting measures: onboarding activation, successful generation, D7 meaningful-learning retention, completed practice per activated learner. Guardrails: privacy incidents, generation failure/latency, error rates, source fidelity, perceived effort and accessibility task success.

### Proposed event taxonomy and funnels

Proposed metadata events: `registration_completed`, `login_succeeded`, `editor_opened`, `source_save_succeeded`, `source_save_failed`, `generation_started`, `generation_succeeded`, `generation_failed`, `set_opened`, `search_submitted`, `flashcard_rated`, `review_queue_opened`, `quiz_started`, `quiz_answer_saved`, `quiz_completed`, `results_viewed`, `share_code_created`, `share_code_copied`, `set_joined`, `challenge_created`, `challenge_started`, `challenge_completed`, `rematch_created`, `exam_plan_saved`, `exam_plan_opened`.

Use server events for committed state changes and frontend events for views/intents. Include pseudonymous user/resource IDs, timestamp, event/schema version, request/run ID, API/local provenance, format and counts where needed. Exclude credentials/tokens, note content, email/usernames, original filenames when identifying, sharing codes, question/answer text, and free-form error content. Define consent/legal basis, retention, deletion and access policy before collection. Retries and refresh should not create duplicate completion events. Distinguish aborted browser activity from server failure.

Proposed funnels:

1. Acquisition/onboarding: registration started → registered → signed in → subject available → first material saved → first generation ready → first meaningful practice.
2. Practice: accessible set opened → quiz started → first answer saved → all answered → quiz completed → results viewed → later comparable practice.
3. Peer adoption: share code created/copied → distinct recipient joined → recipient practiced → challenge created → each player started → both completed → rematch.
4. Exam pacing: plan saved → plan viewed → study queue opened → selected new card first rated → daily target attained → return next day. Instrument whether practice actually belongs to selected sets; the current button opens a global queue.

### Hypothesis-Driven Development and Design Thinking proposals

| Hypothesis (unvalidated) | Method / evidence to collect | Decision criterion to predefine |
|---|---|---|
| H1 Demand: learners want notes-to-practice enough to use it repeatedly | Recruit relevant learners with consent; observe current preparation; prototype task and follow-up usage | Required proportion choosing/returning to tool and qualitative reasons; no invented percentage |
| H2 Usability: combined paste/upload lets a new learner reach first practice without help | Moderated first-session task across supported file types; record completion, assistance and errors | Task-success/time target and critical-blocker definition |
| H3 Trust: generated activities are sufficiently faithful for revision | Review sampled outputs against source using an educator-defined rubric; invite learner corrections in research | Acceptable factual-error/unsupported-content threshold and escalation policy |
| H4 Engagement: due review increases repeated meaningful practice | Pilot or consented randomized comparison of dashboard due prompt; measure D7 practice retention | Minimum meaningful effect, observation window, sample plan and guardrails |
| H5 Social demand: asynchronous challenges lead to additional practice | Interview after actual sharing; compare exposed/eligible cohorts or run an experiment | Incremental completed practice without harmful pressure or privacy confusion |
| H6 Planning: daily goals make exam coverage feel manageable | Observe plan setup/interpretation; diary-style pilot before an exam | Comprehension, feasibility and coverage measures; test cap/global queue confusion |

Proposed Design Thinking progression: **empathize** through actual study observation → **define** evidence-backed needs → **ideate** alternatives such as manual cards, source-assisted generation and due review → **prototype** the riskiest journey → **test** task success and source fidelity → update backlog. Proposed hypothesis funnel: assumption → falsifiable statement → riskiest uncertainty → smallest experiment → instrumentation → agreed evidence threshold → persevere/change/stop. Source code supplies candidate solutions, not proof these stages already happened.

## 11. Quality, Security, and Risk Management

### Existing tests and verification limits

The repository contains **26 test methods**: four authentication tests in `backend/apps/users/tests.py` and 22 in `backend/apps/study_sets/tests.py`. Study-set tests are grouped into `ExamPlanTests`, `StudySetModelTests`, and `StudySetApiTests`. Coverage includes password hashing/registration/login; ownership and model consistency; materials/formats; unique snapshot positions; scoring and historical preservation; deletion cascade; sharing and private progress; challenge matching questions/score gating; queue scheduling; quiz lifecycle; extraction/upload/download validation; outdated content; mocked generation failure/retry; and plan access/daily progress. Presence of tests is verified; a passing run is not claimed.

Gemini and some PDF extraction are mocked in tests. Mocked tests do not establish live provider/model availability, real extraction fidelity for every document, or production behavior. No dedicated frontend automated suite, separate subject test file, coverage threshold, CI workflow or end-to-end browser suite was found. Subject behaviors do receive indirect exercise through study-set setup and ownership tests.

`AGENTS.md` says no formal suite and no Git history; both statements are stale relative to the current checkout. Its requested manual smoke path remains useful: register, login, authenticated requests, subject creation, dashboard and health. A fuller proposed verification should add two-user sharing/privacy, snapshot quiz/challenge lifecycle, due review and plan date/selection behavior. Runtime execution was unavailable here; frontend TypeScript checking passed without emitting files.

Suggested future commands in a configured running development environment:

```bash
docker compose exec backend python manage.py test apps.users apps.study_sets
docker compose exec backend python manage.py check
docker compose exec backend python manage.py showmigrations
docker compose exec frontend npm run build
```

`npm run lint` is documented but should first be checked against the installed Next.js/tooling configuration. Starting or testing the app can create runtime artifacts; none of these commands is represented as already passed here.

### Existing safeguards and validation

- Hashed passwords, write-only registration password, minimum registration length, email syntax validation, JWT identity and default authenticated APIs.
- Owner/member query filtering, owner-subject validation, participant restrictions, per-user learning queries, private plans, distinct eligible challenge players and score gating.
- Uploaded extension/size/readability restrictions, combined-source length limit, model choice/index checks, provider schema/content checks, and generic generation failure messages rather than raw provider responses.
- Database constraints for subject names, memberships, attempt positions, schedule uniqueness and share-code uniqueness; transactions for creation/update, ratings, quiz creation/completion, challenge start, and generated replacement.
- File responses through an authenticated owner route rather than an explicit public media route in `config/urls.py`; original cleanup after transaction commit.
- CORS allowed-origin configuration; standard Django security/CSRF/clickjacking middleware. Middleware presence alone does not establish production transport/cookie hardening.
- Safe local `next` check in login (`/` required and `//` rejected); browser tokens cleared across both storage choices on logout/invalid session.

### Risks and improvement opportunities

Likelihood is not quantified because no runtime/incident data exists. Priorities below are **recommendations**, not original project severity assignments.

| Priority / risk | Evidence and consequence | Proposed mitigation |
|---|---|---|
| High: development configuration used outside local environment | Debug permissive default, wildcard host fallback, development secret fallback, development DB configuration, exposed DB port, dev servers | Explicit production configuration, secret management, restricted hosts/network, TLS, production servers and dependency readiness; do not publish local values |
| High: stolen browser credentials | Access/refresh in localStorage or sessionStorage are readable by injected JavaScript; no server logout/blacklist configured | Threat-model token handling, CSP/XSS defenses, consider secure cookie architecture and revocation requirements |
| High: weak account-abuse controls | Global Django password validators empty; only length restriction here; no configured DRF throttling, email verification or recovery flow | Enable suitable password validation and abuse controls; implement scoped recovery/verification if needed |
| High: sensitive source sent to provider | Generation sends extracted notes to Gemini; sharing serializer exposes extracted source to members | Clear upload/share disclosure, content minimization, current provider policy review, access/retention decisions; original-download restriction alone is insufficient |
| High: AI accuracy and request reliability | Schema validates structure, not truth; synchronous external dependency, no background job or retry budget | Human source-fidelity review, observability, bounded retries, run IDs and async job design if scale warrants |
| Medium/high: concurrent generation/source edits | Provider call occurs before DB lock; concurrent source update can make generated response stale; simultaneous requests can repeat cost/replacement | Source version/hash checks, generation run record, in-flight coordination and concurrency tests |
| Medium: output flags inconsistent with ready content | API can change flags without marking outdated; ready generate short-circuits; edit UI disables flags | Enforce consistent invalidation or immutable output settings and document policy |
| Medium: repeated ratings inflate spaced intervals | Known streak increases per rating, including same-day repetitions in full deck | Define daily review semantics and idempotency; cap or deduplicate within review windows |
| Medium: misleading time analytics | `ApiQuiz.tsx` timer is page elapsed, not reset per item; each save sends current cumulative value; resume resets timer | Track item-active duration and accumulation explicitly; exclude current seconds field from precise per-question timing claims |
| Medium: incomplete history navigation | Results page uses latest attempt, not latest completed; failures appear as no result | Add explicit attempt history/detail route and separate error state; distinguish challenge/practice attempts |
| Medium: predictable quizzes and challenge fairness | Stable question order; true/false transformation has deterministic truth pattern; no independent challenge anti-cheat boundary | Randomize with saved seed, improve statement construction, avoid claiming exam-grade fairness; test generated assessment validity |
| Medium: assessment leakage across attempts | Own completed practice reveals answers that may also occur in a challenge; withholding opponent score does not prevent that | Treat as informal peer practice or design a stronger separate assessment bank/policy |
| Medium: no participant lifecycle controls | Disable code keeps current access; no leave/remove API or expiry | Define ownership, revocation, deletion and downstream attempt/challenge/plan behavior before adding controls |
| Medium: plan can under-allocate work | Daily new-card target capped at ten even if more are needed; plan review button opens global queue; empty plans can survive set removal | Show feasible/at-risk coverage, explain cap and inclusive days, add plan-scoped queue and empty-plan recovery |
| Medium: review sessions lack closure | Rating endpoint reuses newest open session; completion field never set by an exposed flow | Define session boundaries before reporting session counts/durations |
| Medium: extraction/resource protection | Extension/size checks do not prove file safety; PDF/ZIP-based PPTX parsing is synchronous; no OCR/malware scan | Keep parsers patched, set resource limits and consider isolated extraction; communicate text-only limitations |
| Medium: storage consistency | DB transactions do not atomically roll back physical file writes; cleanup relies on successful on-commit storage deletion | Detect orphan files, handle storage cleanup failures, define backups/restore and retention |
| Medium: validation errors not uniformly translated | Django model `full_clean` errors/DB uniqueness can arise outside DRF serializer validation; shared exception wrapper is not configured and only delegates | Map expected validation/constraint failures to useful 4xx; test duplicate subject and race cases |
| Medium: unbounded list payloads/query cost | Sets prefetch all materials/cards/questions; no configured pagination; progress computed per plan | Paginate collections, separate summary/detail payloads, measure ORM/query and response cost |
| Medium: legacy/browser split | Local data not synchronized or migrated; username namespace is not cryptographic isolation; shared-device/browser-data loss risk | Explicit local/account provenance, optional migration/export, shared-device behavior and retention guidance |
| Low/medium: error and accessibility consistency | Profile/SubjectList/results swallow some errors; source download lacks refresh retry; custom interactive widgets unverified live | Standardize errors and retries; exercise keyboard, assistive tech, mobile and network failures |
| Low/medium: operational reproducibility | Some version ranges, Docker npm install, no CI; readiness and migrations not automated | Reproducible installs, CI checks, health/readiness distinction and documented release procedure |

These findings are static-code risks, not proof of exploitation, an observed incident, or a failing runtime test. No unauthorized access or destructive security testing was performed.

## 12. Development and Project Management Evidence

### Verified Git evidence

The checkout has a clean pre-analysis working tree, `main` at `527e9e8`, **29 reachable commits** spanning November 8–14, 2026, and one distinct author-name value in those commits. Personal contributor identifiers are omitted. One author value does not establish actual team size, individual responsibilities, or absence of collaboration. Available branches and remote-tracking references show a mainline plus `feature/...` and `refactor/...` branches. Remote references are local metadata; their current remote-host state was not queried.

| Date | Representative source-history evidence | Defensible interpretation |
|---|---|---|
| Nov 8 | `d3576a5` first commit; `a86b976` repository guidelines; `3ea53a8` frontend-design documentation | Initial repository/instruction assets existed |
| Nov 8 | `815de76`, `07fcf1f` classroom UI and mobile/feedback changes | UI was developed and refined |
| Nov 8 | `3f71ffd` remove study sessions / introduce study sets | A named scope/structure refactor occurred; motivation beyond commit text unknown |
| Nov 8 | `61082a8`, `83d9bd3` authentication and login UI | Authentication implementation/refinement |
| Nov 9 | `967ab39`, `5968ce2` set functionality/UI; merge `74b05a7` from save-flashcard-progress branch | Study-set and progress work integrated |
| Nov 9 | `12cd7d7`, `c8f6823`; merge `24eb60d` | Practice quiz and study-set deletion work integrated |
| Nov 11 | `f109b75`; merge `3e3f4f4` | Code-based sharing integrated |
| Nov 14 | `989d654`, `92749b8`, `fa7322e`; merge `18d9f77` | Challenges, UI changes and flashcard scheduling integrated |
| Nov 14 | `e4df567`, `3edf67c`; merge `527e9e8` | Exam plans and calendar picker integrated |

Merge commit messages explicitly reference pull requests **#1–#11**. They evidence PR-based integration in Git history, but not PR descriptions, review comments, approvals, checks, assignees, discussion quality, or issue linkage. Representative branches cover repository instructions, design skill installation, classroom UI, authentication, set creation, flashcard progress, quizzes, sharing, friend challenges, exam plans, and the study-session refactor. This suggests a feature-branch workflow; no formal branch protection or GitFlow/trunk-based policy is documented.

### What is absent or unknown

| Artifact / process | Evidence assessment |
|---|---|
| Product backlog / issues / project board | No issue export or tracked task board artifact found; do not infer from feature branch names |
| Sprint history / Scrum roles / meetings / estimates | No verifiable records; cannot infer Sprint duration, velocity, team roles or ceremonies |
| Design Thinking / hypothesis experiments | No customer interviews, observation records, survey datasets, test results or experiment logs found |
| PR review and approvals | Only merge message references available locally |
| CI/CD | No tracked `.github` workflow or other evident pipeline configuration found |
| Releases | No local tags from `git tag`; no release notes or deployment history found; package version is not evidence of a released product |
| Production environment / users / revenue | Unknown; local Compose and example configuration are not deployment or adoption records |
| Contributor activity | Commit chronology and one author-name value only; no fabricated role assignments or productivity measures |

`AGENTS.md` supplies repository conventions, recommended manual checks, commit style and PR-description expectations. It is guidance, not evidence that every change followed those checks. The assignment describes a one-month course project, but the observed Git window is one week; neither establishes a one-week Sprint or complete project duration.

## 13. Recommended Diagrams and Agile Artifacts

All recommendations below use this repository's domain. Existing source diagrams do not establish that these artifacts were historically maintained.

| Artifact | What it should show for StudyBuddy | Evidence / caution |
|---|---|---|
| Use Case Diagram | Visitor registration/login; learner subjects, collection, cards, quiz, plans; resource owner maintenance/sharing; participant read/practice; two challenge players; Gemini generation; operator setup | UC01–UC25; owner/participant specialize resource relationships, not global account classes |
| Activity Diagram | W1 source-to-practice with readable-source/provider decisions; W4 all-answered finish; W5 two parallel player lanes; W6 pacing/review | Include preserved-source retry and shared member privacy; no fabricated approval step |
| Sequence Diagram | Browser → API → extraction/DB → Gemini → validated replacement; quiz save/finish; code join; two-player score gate; token refresh | Section 9 supplies one; show separate save and generation requests and actual transaction boundaries |
| State Machine Diagram | Generation pending/ready/failed/outdated; quiz in-progress/completed; separate challenge player states; share-code state vs membership | Section 5; mark derived waiting/result and date status as derived |
| Entity Relationship Diagram | User, Subject, StudySet, Material, Flashcard, Question, Attempt/Item, membership, challenge, ReviewSession/Review/Schedule, ExamPlan bridge | Section 8 cardinalities, nullable origins and cascade behavior; omit abstract model tables |
| System Architecture Diagram | Browser/Next assets, Django API, PostgreSQL, media volume, browser persistence, Gemini, Compose boundary and exposed ports | Section 9; distinguish local deployment from a proposed production setup |
| Customer Journey Map | First-time material owner, returning due reviewer, invited participant, exam planner; goals, touchpoints, decisions and recovery | W1/W3/W5/W6; emotions and pain severity remain research hypotheses |
| Before/After Storyboard | Passive notes → saved source → verified activities → recall/result → scheduled return; peer file duplication → shared set/private progress | Section 7; never portray fictional interviews/testimonial outcomes as evidence |
| Epic and User Story Hierarchy | EP1–EP9 → US01–US24 → child stories, with implemented/proposed tags | Section 6; label reconstructed, no invented Sprint membership |
| User Story Map | Backbone: access → organize → import → generate → practice → understand → return → collaborate → plan; vertical slices by MVP/follow-on | Tie each step to UC IDs and separate legacy compatibility |
| Product Backlog | Prioritized security/runtime assurance, core flow fixes, reporting/instrumentation, planning/peer improvements with acceptance criteria | Section 6 and risk table; estimates/owners need real team agreement |
| Business Model Canvas | Proposed value: notes-to-practice and guided review; possible learners/education stakeholders; browser distribution; AI/hosting costs; key activities and resources | Revenue, partnerships, acquisition channels and customer segments are hypotheses; no payment or institutional contracts exist |
| Hypothesis Testing Funnel | H1–H6 assumptions → research/experiment design → measured behavior/source quality → decision → backlog change | Section 10; define falsification thresholds before collecting data |
| Product Analytics Funnel | Register → save → ready generation → meaningful practice → results/review → return; sharing/challenge and exam-plan branches | Section 10; existing DB records cover only part, views/failures/cohorts need proposed instrumentation |

For an academic presentation, prioritize one coherent example through multiple views: a learner creates a source-backed set, shares it, both learners practice privately, and a challenge compares snapshots. Use a second example for due review and exam pacing because those share schedules/review history but have different business goals. Include an explicit legend for actual, inferred and proposed elements on every diagram.

### Suggested evidence-backed academic artifact pack

1. Product brief: section 1 facts and clearly stated problem assumptions.
2. Stakeholder/permission model: section 2 and actual ownership rules.
3. Reconstructed backlog/story map: section 6, linked to UC and F IDs.
4. System specification: sections 3–5 and 8–9, including boundaries and failure paths.
5. Design Thinking research plan: section 7 scenarios and section 10 hypotheses, followed by actual observations when available.
6. Product experiment/analytics plan: event schema, cohort definitions and pre-agreed decision criteria from section 10.
7. Quality/risk register: section 11, assigned and updated by the real team after validation.
8. Development evidence appendix: section 12 Git facts and test sources, without invented historical process claims.

## 14. Project Summary

StudyBuddy's core idea is to turn saved study material into reusable recall and self-assessment activities, then help learners return through scheduling, exam pacing and peer interaction. The intended educational value is plausible but not yet validated by outcomes, adoption data, interviews or experiments in this repository.

The principal human actor is one authenticated learner with context-dependent owner, participant, challenger and opponent relationships. Supporting actors are the operator/staff and Gemini service. Major modules are identity, private subjects, source-backed study sets, extraction/generation, personal flashcard review/scheduling, snapshot quizzes/results, code-based sharing, asynchronous challenges, exam planning, overview/profile and legacy browser compatibility.

The most important use cases are save/generate/retry (UC06–UC08), personal recall/due review (UC11–UC12), quiz start/resume/finish/results (UC13–UC15), share/join (UC16–UC17), challenge comparison (UC18–UC20) and exam pacing (UC21–UC22). End-to-end workflows preserve source across generation failures, keep practice scoped to participants, snapshot quiz/challenge content, and compute date-based guidance from personal history.

**Current implementation:** a substantial development application exists in Django/Next.js/PostgreSQL with migrations, 26 backend test methods and feature-branch/PR merge evidence. Frontend type checking passed during this analysis. Full runtime behavior, test outcomes, database state, production deployment and current AI-provider compatibility remain unverified here.

**Strengths:** consistent resource ownership, private shared-set practice, validated structured AI integration, independent source persistence, historical snapshots, explicit failure retry, scheduled review, and broad business workflows suitable for course diagrams and reconstructed Agile requirements.

**Limitations:** development-oriented deployment/security defaults; no product analytics program or validated learning outcomes; limited progress history; synchronous generation and concurrency concerns; simplistic interval/quiz selection and misleading item timing; incomplete access/session lifecycle controls; global review versus plan-specific targets; and a separate browser-only legacy data boundary.

This document provides a source-backed baseline. Proposed Agile, Design Thinking and analytics artifacts become project-management evidence only when the real team adopts them and records actual decisions, work and validation results.
