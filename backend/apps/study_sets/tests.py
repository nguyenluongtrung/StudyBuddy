from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError, transaction
from django.test import TestCase, override_settings
from tempfile import TemporaryDirectory
from io import BytesIO
from types import SimpleNamespace
from unittest.mock import patch

from pptx import Presentation
from pypdf import PdfWriter
from rest_framework.test import APIClient

from apps.subjects.models import Subject

from .models import (
    ExamPlan, Flashcard, FlashcardReview, FlashcardReviewSession, FlashcardSchedule, Question, QuizAttempt,
    QuizAttemptQuestion, StudyMaterial, StudySet, StudySetParticipant,
)


class ExamPlanTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.owner = user_model.objects.create_user(username="planner", password="test-password")
        self.other = user_model.objects.create_user(username="friend", password="test-password")
        self.own_subject = Subject.objects.create(owner=self.owner, name="Biology")
        other_subject = Subject.objects.create(owner=self.other, name="Math")
        self.study_set = StudySet.objects.create(owner=self.owner, subject=self.own_subject, title="Cells")
        self.other_set = StudySet.objects.create(owner=self.other, subject=other_subject, title="Algebra")
        self.cards = [Flashcard.objects.create(study_set=self.study_set, front=f"Card {i}", back="Answer") for i in range(3)]
        self.client = APIClient()
        self.client.force_authenticate(self.owner)

    def test_plan_access_and_selected_set_validation(self):
        from datetime import timedelta
        from django.utils import timezone

        url = "/api/exam-plans/"
        exam_date = (timezone.localdate() + timedelta(days=2)).isoformat()
        data = {"title": "Biology final", "exam_date": exam_date, "study_set_ids": [self.study_set.id]}
        self.assertEqual(self.client.post(url, {**data, "study_set_ids": []}, format="json").status_code, 400)
        self.assertEqual(self.client.post(url, {**data, "study_set_ids": [self.other_set.id]}, format="json").status_code, 400)
        self.assertEqual(self.client.post(url, {**data, "exam_date": "2020-01-01"}, format="json").status_code, 400)
        created = self.client.post(url, data, format="json")
        self.assertEqual(created.status_code, 201)
        self.assertEqual(created.data["daily_progress"]["daily_goal"], 1)
        plan_url = f"{url}{created.data['id']}/"
        self.assertEqual(self.client.patch(plan_url, {"title": "Updated"}, format="json").status_code, 200)
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.get(url).data, [])
        self.assertEqual(self.client.get(plan_url).status_code, 404)
        self.assertEqual(self.client.delete(plan_url).status_code, 404)
        membership = StudySetParticipant.objects.create(study_set=self.study_set, user=self.other)
        shared_plan = self.client.post(url, data, format="json")
        self.assertEqual(shared_plan.status_code, 201)
        membership.delete()
        hidden = self.client.get(f"{url}{shared_plan.data['id']}/").data
        self.assertEqual(hidden["study_set_ids"], [])
        self.assertEqual(hidden["study_set_titles"], [])
        self.assertEqual(hidden["daily_progress"]["unseen_cards"], 0)

    def test_daily_goal_tracks_first_reviews_and_due_cards(self):
        from datetime import timedelta
        from django.utils import timezone

        plan = ExamPlan.objects.create(owner=self.owner, title="Biology final", exam_date=timezone.localdate() + timedelta(days=1))
        plan.study_sets.add(self.study_set)
        url = f"/api/exam-plans/{plan.id}/"
        initial = self.client.get(url).data["daily_progress"]
        self.assertEqual((initial["daily_goal"], initial["new_cards_today"], initial["unseen_cards"]), (2, 0, 3))
        self.client.post(f"/api/study-sets/{self.study_set.id}/flashcard-progress/", {
            "flashcard_id": self.cards[0].id, "feedback": "known"
        })
        updated = self.client.get(url).data["daily_progress"]
        self.assertEqual((updated["daily_goal"], updated["new_cards_today"], updated["unseen_cards"]), (2, 1, 2))
        schedule = FlashcardSchedule.objects.get(user=self.owner, flashcard=self.cards[0])
        schedule.due_on = timezone.localdate() - timedelta(days=1)
        schedule.save(update_fields=["due_on"])
        self.assertEqual(self.client.get(url).data["daily_progress"]["due_cards"], 1)


class StudySetModelTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.owner = user_model.objects.create_user(username="owner", password="test-password")
        self.other = user_model.objects.create_user(username="other", password="test-password")
        self.subject = Subject.objects.create(owner=self.owner, name="Biology")
        self.other_subject = Subject.objects.create(owner=self.other, name="Chemistry")
        self.study_set = StudySet.objects.create(owner=self.owner, subject=self.subject, title="Cells")

    def question(self, **overrides):
        values = {
            "study_set": self.study_set,
            "prompt": "What is a cell?",
            "question_type": Question.Type.MULTIPLE_CHOICE,
            "difficulty": Question.Difficulty.FUNDAMENTAL,
            "options": ["Unit of life", "A molecule"],
            "correct_index": 0,
            "explanation": "Cells are the basic unit of life.",
        }
        values.update(overrides)
        return Question.objects.create(**values)

    def test_subject_and_source_must_match_study_set(self):
        with self.assertRaises(ValidationError):
            StudySet.objects.create(owner=self.owner, subject=self.other_subject, title="Invalid")

        other_set = StudySet.objects.create(owner=self.other, subject=self.other_subject, title="Other")
        material = StudyMaterial.objects.create(
            study_set=other_set, title="Notes", kind=StudyMaterial.Kind.TEXT, content="Atoms"
        )
        with self.assertRaises(ValidationError):
            self.question(source_material=material)

    def test_material_and_both_question_formats(self):
        material = StudyMaterial.objects.create(
            study_set=self.study_set, title="Notes", kind=StudyMaterial.Kind.TEXT, content="Cells divide."
        )
        self.assertEqual(material.extracted_text, "Cells divide.")
        self.assertEqual(material.status, StudyMaterial.Status.READY)
        material.content = "Cells grow."
        material.save(update_fields={"content"})
        material.refresh_from_db()
        self.assertEqual(material.extracted_text, "Cells grow.")
        self.question(source_material=material)
        self.question(
            prompt="Cells divide.", question_type=Question.Type.TRUE_FALSE,
            options=["True", "False"], correct_index=0,
        )
        with self.assertRaises(ValidationError):
            self.question(question_type=Question.Type.TRUE_FALSE)
        with self.assertRaises(ValidationError):
            self.question(correct_index=4)

    def test_uploaded_material_starts_pending_extraction(self):
        with TemporaryDirectory() as media_root, override_settings(MEDIA_ROOT=media_root):
            material = StudyMaterial.objects.create(
                study_set=self.study_set, title="Lecture", kind=StudyMaterial.Kind.FILE,
                file=SimpleUploadedFile("lecture.txt", b"Study notes"),
            )
            self.assertTrue(material.file.name.startswith("study-materials/"))
            self.assertEqual(material.status, StudyMaterial.Status.PENDING)
            self.assertEqual(material.extracted_text, "")
            self.assertTrue(material.file.storage.exists(material.file.name))
            with self.captureOnCommitCallbacks(execute=True):
                self.study_set.delete()
            self.assertFalse(material.file.storage.exists(material.file.name))

    def test_quiz_scoring_and_historical_snapshot(self):
        question = self.question()
        attempt = QuizAttempt.objects.create(
            study_set=self.study_set, user=self.owner, requested_format=QuizAttempt.Format.MULTIPLE_CHOICE,
            requested_count=1, requested_difficulty=Question.Difficulty.FUNDAMENTAL,
        )
        item = attempt.add_question(question, position=0)
        item.selected_index = 0
        item.seconds_spent = 12
        item.save(update_fields={"selected_index", "seconds_spent"})
        item.refresh_from_db()
        attempt.finish()

        question.prompt = "Changed question"
        question.explanation = "Changed explanation"
        question.save()
        item.refresh_from_db()
        self.assertEqual((attempt.correct_count, attempt.total_count, attempt.score_percent), (1, 1, 100))
        self.assertEqual(item.prompt, "What is a cell?")
        self.assertEqual(item.explanation, "Cells are the basic unit of life.")
        self.assertTrue(item.is_correct)
        with self.assertRaises(ValidationError):
            item.save()

    def test_attempt_position_is_unique(self):
        question = self.question()
        attempt = QuizAttempt.objects.create(
            study_set=self.study_set, user=self.owner, requested_format=QuizAttempt.Format.MIXED,
            requested_count=2, requested_difficulty=Question.Difficulty.BALANCED,
        )
        attempt.add_question(question, position=0)
        with self.assertRaises((ValidationError, IntegrityError)):
            with transaction.atomic():
                attempt.add_question(question, position=0)

    def test_flashcard_reviews_and_set_deletion_cascade(self):
        card = Flashcard.objects.create(study_set=self.study_set, front="Cell?", back="Unit of life")
        first = FlashcardReviewSession.objects.create(study_set=self.study_set, user=self.owner)
        second = FlashcardReviewSession.objects.create(study_set=self.study_set, user=self.owner)
        FlashcardReview.record(first, card, FlashcardReview.Feedback.LEARNING)
        FlashcardReview.record(second, card, FlashcardReview.Feedback.KNOWN)
        card.front = "Changed"
        card.save()
        self.assertEqual(list(FlashcardReview.objects.values_list("front", flat=True)), ["Cell?", "Cell?"])

        other_set = StudySet.objects.create(owner=self.other, subject=self.other_subject, title="Other")
        other_card = Flashcard.objects.create(study_set=other_set, front="Atom?", back="Matter")
        with self.assertRaises(ValidationError):
            FlashcardReview.record(first, other_card, FlashcardReview.Feedback.KNOWN)

        self.study_set.delete()
        self.assertFalse(FlashcardReviewSession.objects.exists())
        self.assertFalse(FlashcardReview.objects.exists())
        self.assertFalse(Flashcard.objects.filter(pk=card.pk).exists())
        self.assertTrue(Flashcard.objects.filter(pk=other_card.pk).exists())


class StudySetApiTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.owner = user_model.objects.create_user(username="api_owner", password="test-password")
        self.other = user_model.objects.create_user(username="api_other", password="test-password")
        self.subject = Subject.objects.create(owner=self.owner, name="Biology")
        self.other_subject = Subject.objects.create(owner=self.other, name="Chemistry")
        self.client = APIClient()
        self.client.force_authenticate(self.owner)
        self.form = {"title": "Cells", "subject_id": self.subject.pk, "notes": "Cells divide.",
                     "generate_flashcards": "true", "generate_quiz": "true"}

    def test_invite_grants_read_and_practice_with_private_progress(self):
        study_set = StudySet.objects.create(owner=self.owner, subject=self.subject, title="Cells")
        card = Flashcard.objects.create(study_set=study_set, front="Cell?", back="Unit of life")
        Question.objects.create(
            study_set=study_set, prompt="What is a cell?", question_type=Question.Type.MULTIPLE_CHOICE,
            difficulty=Question.Difficulty.BALANCED, options=["Unit of life", "Atom"],
            correct_index=0, explanation="Cells are units of life.",
        )
        base = f"/api/study-sets/{study_set.pk}/"
        share_url = f"{base}share-code/"
        join_url = "/api/study-sets/join/"
        self.assertEqual(self.client.get(share_url).data["code"], None)
        code = self.client.post(share_url).data["code"]
        self.assertEqual(len(code), 12)
        self.assertEqual(self.client.post(share_url).data["code"], code)
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.get(base).status_code, 404)
        self.assertEqual(self.client.post(share_url).status_code, 404)
        self.assertEqual(self.client.post(join_url, {"code": "bad-code"}).status_code, 400)
        formatted_code = f"{code[:4]}-{code[4:8]}-{code[8:]}"
        self.assertEqual(self.client.post(join_url, {"code": formatted_code.lower()}).status_code, 200)
        self.assertEqual(self.client.post(join_url, {"code": code}).status_code, 200)
        self.assertEqual(self.client.get(base).data["is_owner"], False)
        self.assertEqual(len(self.client.get("/api/study-sets/").data), 1)
        self.assertEqual(self.client.patch(base, {"title": "Changed"}).status_code, 404)
        self.assertEqual(self.client.delete(base).status_code, 404)
        self.assertEqual(self.client.post(f"{base}generate/").status_code, 404)
        progress_url = f"{base}flashcard-progress/"
        self.assertEqual(self.client.post(progress_url, {"flashcard_id": card.id, "feedback": "known"}).data["known_flashcard_ids"], [card.id])
        quiz_url = f"{base}quiz-attempts/"
        friend_attempt = self.client.post(quiz_url, {"format": "mixed", "count": 1, "difficulty": 2})
        self.assertEqual(friend_attempt.status_code, 201)
        self.client.force_authenticate(self.owner)
        self.assertEqual(self.client.get(progress_url).data["known_flashcard_ids"], [])
        self.assertIsNone(self.client.get(quiz_url).data)
        self.assertEqual(self.client.get(f"{quiz_url}{friend_attempt.data['id']}/").status_code, 404)
        self.assertEqual(self.client.delete(share_url).status_code, 204)
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.get(base).status_code, 200)
        newcomer = get_user_model().objects.create_user(username="newcomer", password="test-password")
        self.client.force_authenticate(newcomer)
        self.assertEqual(self.client.post(join_url, {"code": code}).status_code, 400)

    def test_friend_challenge_uses_same_questions_and_hides_score_until_both_finish(self):
        study_set = StudySet.objects.create(owner=self.owner, subject=self.subject, title="Cells")
        StudySetParticipant.objects.create(study_set=study_set, user=self.other)
        question = Question.objects.create(
            study_set=study_set, prompt="What is a cell?", question_type=Question.Type.MULTIPLE_CHOICE,
            difficulty=Question.Difficulty.BALANCED, options=["Unit of life", "Atom"],
            correct_index=0, explanation="Cells are units of life.",
        )
        base = "/api/study-sets/challenges/"
        players = self.client.get(f"/api/study-sets/{study_set.pk}/challenge-players/")
        self.assertEqual(players.data, [{"id": self.other.id, "username": self.other.username}])
        self.assertEqual(self.client.post(base, {"study_set_id": study_set.id, "opponent_id": self.owner.id}).status_code, 400)
        created = self.client.post(base, {"study_set_id": study_set.id, "opponent_id": self.other.id, "count": 5})
        self.assertEqual(created.status_code, 201)
        challenge_id = created.data["id"]
        start_url = f"{base}{challenge_id}/start/"
        first = self.client.post(start_url)
        self.assertEqual(first.status_code, 200)
        self.assertEqual(self.client.post(start_url).data["id"], first.data["id"])
        self.assertNotIn("correct_index", first.data["questions"][0])
        question.prompt = "Changed after challenge"
        question.save()
        self.client.force_authenticate(self.other)
        self.assertEqual(len(self.client.get(base).data), 1)
        second = self.client.post(start_url)
        self.assertEqual(second.status_code, 200)
        self.assertEqual(first.data["questions"][0]["question"], second.data["questions"][0]["question"])
        second_item = second.data["questions"][0]["id"]
        self.client.post(f"/api/study-sets/{study_set.id}/quiz-attempts/{second.data['id']}/answer/",
                         {"question_id": second_item, "selected_index": 1})
        self.client.post(f"/api/study-sets/{study_set.id}/quiz-attempts/{second.data['id']}/finish/")
        self.assertIsNone(self.client.get(base).data[0]["other_score"])
        self.client.force_authenticate(self.owner)
        self.assertIsNone(self.client.get(base).data[0]["other_score"])
        first_item = first.data["questions"][0]["id"]
        self.client.post(f"/api/study-sets/{study_set.id}/quiz-attempts/{first.data['id']}/answer/",
                         {"question_id": first_item, "selected_index": 0})
        self.client.post(f"/api/study-sets/{study_set.id}/quiz-attempts/{first.data['id']}/finish/")
        result = self.client.get(base).data[0]
        self.assertEqual((result["my_score"], result["other_score"]), (100, 0))
        stranger = get_user_model().objects.create_user(username="stranger", password="test-password")
        self.client.force_authenticate(stranger)
        self.assertEqual(self.client.get(base).data, [])
        self.assertEqual(self.client.post(start_url).status_code, 404)
        self.assertEqual(self.client.post(base, {"study_set_id": study_set.id, "opponent_id": self.owner.id}).status_code, 404)

    def test_authentication_and_subject_ownership(self):
        response = self.client.post("/api/study-sets/", {**self.form, "subject_id": self.other_subject.pk})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(StudySet.objects.count(), 0)
        self.client.force_authenticate(user=None)
        self.assertEqual(self.client.get("/api/study-sets/").status_code, 401)

    def test_delete_study_set_is_owner_scoped(self):
        own_set = StudySet.objects.create(owner=self.owner, subject=self.subject, title="Cells")
        other_set = StudySet.objects.create(owner=self.other, subject=self.other_subject, title="Atoms")
        own_url = f"/api/study-sets/{own_set.pk}/"
        other_url = f"/api/study-sets/{other_set.pk}/"
        self.assertEqual(self.client.delete(other_url).status_code, 404)
        self.assertTrue(StudySet.objects.filter(pk=other_set.pk).exists())
        self.assertEqual(self.client.delete(own_url).status_code, 204)
        self.assertFalse(StudySet.objects.filter(pk=own_set.pk).exists())
        self.client.force_authenticate(user=None)
        self.assertEqual(self.client.delete(other_url).status_code, 401)

    def test_flashcard_progress_is_saved_and_scoped_to_owner(self):
        study_set = StudySet.objects.create(owner=self.owner, subject=self.subject, title="Cells")
        card = Flashcard.objects.create(study_set=study_set, front="Cell?", back="Unit of life")
        other_set = StudySet.objects.create(owner=self.other, subject=self.other_subject, title="Atoms")
        other_card = Flashcard.objects.create(study_set=other_set, front="Atom?", back="Matter")
        url = f"/api/study-sets/{study_set.pk}/flashcard-progress/"

        self.assertEqual(self.client.get(url).data["known_flashcard_ids"], [])
        self.assertEqual(self.client.post(url, {"flashcard_id": other_card.pk, "feedback": "known"}).status_code, 400)
        self.assertEqual(self.client.post(url, {"flashcard_id": card.pk, "feedback": "invalid"}).status_code, 400)
        self.assertEqual(FlashcardReview.objects.count(), 0)
        self.assertEqual(self.client.post(url, {"flashcard_id": card.pk, "feedback": "known"}).data["known_flashcard_ids"], [card.pk])
        self.assertEqual(self.client.get(url).data["known_flashcard_ids"], [card.pk])
        self.assertEqual(self.client.post(url, {"flashcard_id": card.pk, "feedback": "learning"}).data["known_flashcard_ids"], [])
        self.assertEqual(FlashcardReview.objects.count(), 2)
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.client.force_authenticate(user=None)
        self.assertEqual(self.client.get(url).status_code, 401)

    def test_review_queue_schedules_answers_and_keeps_shared_progress_private(self):
        from datetime import timedelta
        from django.utils import timezone

        study_set = StudySet.objects.create(owner=self.owner, subject=self.subject, title="Cells")
        StudySetParticipant.objects.create(study_set=study_set, user=self.other)
        first = Flashcard.objects.create(study_set=study_set, front="First", back="One")
        second = Flashcard.objects.create(study_set=study_set, front="Second", back="Two")
        queue_url = "/api/study-sets/review-today/"
        progress_url = f"/api/study-sets/{study_set.pk}/flashcard-progress/"
        self.assertEqual({item["id"] for item in self.client.get(queue_url).data}, {first.pk, second.pk})

        self.client.post(progress_url, {"flashcard_id": first.pk, "feedback": "known"})
        schedule = FlashcardSchedule.objects.get(user=self.owner, flashcard=first)
        self.assertEqual((schedule.known_streak, schedule.due_on), (1, timezone.localdate() + timedelta(days=3)))
        self.assertEqual([item["id"] for item in self.client.get(queue_url).data], [second.pk])
        schedule.due_on = timezone.localdate()
        schedule.save(update_fields=["due_on"])
        self.client.post(progress_url, {"flashcard_id": first.pk, "feedback": "known"})
        schedule.refresh_from_db()
        self.assertEqual((schedule.known_streak, schedule.due_on), (2, timezone.localdate() + timedelta(days=7)))
        self.client.post(progress_url, {"flashcard_id": first.pk, "feedback": "learning"})
        schedule.refresh_from_db()
        self.assertEqual((schedule.known_streak, schedule.due_on), (0, timezone.localdate() + timedelta(days=1)))

        self.client.force_authenticate(self.other)
        self.assertEqual({item["id"] for item in self.client.get(queue_url).data}, {first.pk, second.pk})
        self.client.force_authenticate(user=None)
        self.assertEqual(self.client.get(queue_url).status_code, 401)

    def test_practice_quiz_lifecycle_and_owner_scope(self):
        study_set = StudySet.objects.create(owner=self.owner, subject=self.subject, title="Cells")
        question = Question.objects.create(
            study_set=study_set, prompt="What is a cell?", question_type=Question.Type.MULTIPLE_CHOICE,
            difficulty=Question.Difficulty.BALANCED, options=["Unit of life", "Atom"],
            correct_index=0, explanation="Cells are units of life.",
        )
        url = f"/api/study-sets/{study_set.pk}/quiz-attempts/"
        detail = self.client.get(f"/api/study-sets/{study_set.pk}/").data
        self.assertNotIn("correct", str(detail["questions"]))
        self.assertEqual(self.client.post(url, {"format": "mixed", "count": 0, "difficulty": 2}).status_code, 400)
        created = self.client.post(url, {"format": "true_false", "count": 1, "difficulty": 1})
        self.assertEqual(created.status_code, 201)
        self.assertEqual(len(created.data["questions"]), 1)
        self.assertEqual(created.data["questions"][0]["answers"], ["True", "False"])
        self.assertNotIn("correct_index", created.data["questions"][0])
        attempt_id = created.data["id"]
        item_id = created.data["questions"][0]["id"]
        attempt_url = f"{url}{attempt_id}/"
        self.assertEqual(self.client.post(f"{attempt_url}finish/").status_code, 400)
        self.assertEqual(self.client.post(f"{attempt_url}answer/", {
            "question_id": item_id, "selected_index": 2,
        }).status_code, 400)
        self.assertEqual(self.client.post(f"{attempt_url}answer/", {
            "question_id": item_id, "selected_index": 0, "seconds_spent": 12,
        }).status_code, 200)
        self.assertNotIn("correct_index", self.client.get(attempt_url).data["questions"][0])
        finished = self.client.post(f"{attempt_url}finish/")
        self.assertEqual(finished.status_code, 200)
        self.assertEqual(finished.data["correct_count"], 1)
        self.assertEqual(finished.data["questions"][0]["explanation"], question.explanation)
        self.assertEqual(self.client.post(f"{attempt_url}answer/", {
            "question_id": item_id, "selected_index": 1,
        }).status_code, 400)
        self.assertEqual(self.client.get(url).data["id"], attempt_id)
        multiple_choice = self.client.post(url, {"format": "multiple_choice", "count": 1, "difficulty": 3})
        self.assertEqual(multiple_choice.status_code, 201)
        self.assertEqual(multiple_choice.data["questions"][0]["answers"], ["Unit of life", "Atom"])
        self.assertEqual(self.client.get(url).data["id"], multiple_choice.data["id"])
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.get(attempt_url).status_code, 404)
        self.client.force_authenticate(user=None)
        self.assertEqual(self.client.get(url).status_code, 401)

    def test_combined_source_and_owner_filtered_detail(self):
        with TemporaryDirectory() as media_root, override_settings(MEDIA_ROOT=media_root):
            upload = SimpleUploadedFile("notes.md", b"Mitochondria make ATP.", content_type="text/markdown")
            response = self.client.post("/api/study-sets/", {**self.form, "file": upload}, format="multipart")
            self.assertEqual(response.status_code, 201)
            study_set = StudySet.objects.get(pk=response.data["id"])
            self.assertEqual(study_set.materials.count(), 2)
            self.assertEqual(study_set.materials.get(kind="file").extracted_text, "Mitochondria make ATP.")
            self.client.force_authenticate(self.other)
            self.assertEqual(self.client.get(f"/api/study-sets/{study_set.pk}/").status_code, 404)
            self.assertEqual(len(self.client.get("/api/study-sets/").data), 0)

    def test_text_and_markdown_uploads(self):
        with TemporaryDirectory() as media_root, override_settings(MEDIA_ROOT=media_root):
            for filename in ("lecture.txt", "lecture.md"):
                with self.subTest(filename=filename):
                    upload = SimpleUploadedFile(filename, b"Readable source")
                    response = self.client.post("/api/study-sets/", {**self.form, "file": upload}, format="multipart")
                    self.assertEqual(response.status_code, 201)

    def test_powerpoint_upload_and_protected_download(self):
        deck = Presentation()
        slide = deck.slides.add_slide(deck.slide_layouts[5])
        slide.shapes.title.text = "Cell structure"
        stream = BytesIO()
        deck.save(stream)
        with TemporaryDirectory() as media_root, override_settings(MEDIA_ROOT=media_root):
            upload = SimpleUploadedFile("lecture.pptx", stream.getvalue())
            response = self.client.post("/api/study-sets/", {**self.form, "file": upload}, format="multipart")
            self.assertEqual(response.status_code, 201)
            self.assertIn("Cell structure", StudySet.objects.get(pk=response.data["id"]).materials.get(kind="file").extracted_text)
            url = response.data["materials"][1]["download_url"]
            self.assertEqual(self.client.get(f"/api{url}").status_code, 200)
            code = self.client.post(f"/api/study-sets/{response.data['id']}/share-code/").data["code"]
            self.client.force_authenticate(self.other)
            self.assertEqual(self.client.post("/api/study-sets/join/", {"code": code}).status_code, 200)
            shared = self.client.get(f"/api/study-sets/{response.data['id']}/").data
            self.assertIsNone(shared["materials"][1]["download_url"])
            self.assertEqual(self.client.get(f"/api{url}").status_code, 404)

    def test_invalid_and_textless_pdf_uploads(self):
        for filename, contents in (("bad.exe", b"not allowed"), ("bad.pdf", b"invalid pdf")):
            with self.subTest(filename=filename):
                response = self.client.post("/api/study-sets/", {**self.form, "file": SimpleUploadedFile(filename, contents)}, format="multipart")
                self.assertEqual(response.status_code, 400)
                self.assertIn("file", response.data)
        pdf = BytesIO()
        writer = PdfWriter()
        writer.add_blank_page(width=200, height=200)
        writer.write(pdf)
        response = self.client.post("/api/study-sets/", {**self.form, "file": SimpleUploadedFile("scan.pdf", pdf.getvalue())}, format="multipart")
        self.assertEqual(response.status_code, 400)
        self.assertIn("paste the text", str(response.data).lower())
        self.assertEqual(StudySet.objects.count(), 0)

    @patch("apps.study_sets.extraction.PdfReader")
    def test_pdf_text_is_saved(self, reader):
        reader.return_value.pages = [SimpleNamespace(extract_text=lambda: "Cell membrane controls transport.")]
        with TemporaryDirectory() as media_root, override_settings(MEDIA_ROOT=media_root):
            response = self.client.post("/api/study-sets/", {**self.form, "file": SimpleUploadedFile("lecture.pdf", b"%PDF-1.4")}, format="multipart")
            self.assertEqual(response.status_code, 201)
            self.assertEqual(StudySet.objects.get(pk=response.data["id"]).materials.get(kind="file").extracted_text,
                             "Cell membrane controls transport.")

    def test_replacing_file_marks_content_outdated(self):
        with TemporaryDirectory() as media_root, override_settings(MEDIA_ROOT=media_root):
            created = self.client.post("/api/study-sets/", {**self.form, "file": SimpleUploadedFile("old.txt", b"Old content")}, format="multipart")
            self.assertEqual(created.status_code, 201)
            updated = self.client.patch(f"/api/study-sets/{created.data['id']}/",
                                        {"file": SimpleUploadedFile("new.txt", b"New content")}, format="multipart")
            self.assertEqual(updated.status_code, 200)
            self.assertEqual(updated.data["generation_status"], "outdated")
            self.assertEqual(StudySet.objects.get(pk=created.data["id"]).materials.get(kind="file").extracted_text, "New content")

    @patch.dict("os.environ", {"GEMINI_API_KEY": "test-key", "GEMINI_MODEL": "gemini-3.5-flash-lite"})
    @patch("apps.study_sets.generation.genai.Client")
    def test_generation_replaces_content_and_failure_can_retry(self, gemini_client):
        created = self.client.post("/api/study-sets/", self.form, format="multipart")
        self.assertEqual(created.status_code, 201)
        study_set_id = created.data["id"]
        url = f"/api/study-sets/{study_set_id}/generate/"
        gemini_client.return_value.models.generate_content.side_effect = RuntimeError("provider down")
        self.assertEqual(self.client.post(url).status_code, 502)
        self.assertEqual(StudySet.objects.get(pk=study_set_id).generation_status, "failed")
        output = SimpleNamespace(parsed={
            "flashcards": [{"front": "What is a cell?", "back": "Basic unit of life"}],
            "questions": [{"question": "What is a cell?", "answers": ["Unit of life", "Atom", "Tissue", "Organ"],
                           "correct": 0, "explanation": "Cells are the basic unit of life."}],
        })
        gemini_client.return_value.models.generate_content.side_effect = None
        gemini_client.return_value.models.generate_content.return_value = output
        self.assertEqual(self.client.post(url).status_code, 200)
        self.assertEqual(gemini_client.return_value.models.generate_content.call_args.kwargs["model"],
                         "gemini-3.5-flash-lite")
        self.assertEqual(self.client.post(url).status_code, 200)
        self.assertEqual(StudySet.objects.get(pk=study_set_id).flashcards.count(), 1)
        self.assertEqual(StudySet.objects.get(pk=study_set_id).questions.count(), 1)
        edited = self.client.patch(f"/api/study-sets/{study_set_id}/", {"notes": "Cells have membranes."}, format="multipart")
        self.assertEqual(edited.status_code, 200)
        self.assertEqual(edited.data["generation_status"], "outdated")
        self.assertEqual(StudySet.objects.get(pk=study_set_id).flashcards.count(), 1)


class QuizLeaderboardTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.owner = user_model.objects.create_user(username="ranking_owner")
        self.friend = user_model.objects.create_user(username="ranking_friend")
        self.outsider = user_model.objects.create_user(username="ranking_outsider")
        subject = Subject.objects.create(owner=self.owner, name="Biology")
        self.study_set = StudySet.objects.create(owner=self.owner, subject=subject, title="Cells")
        StudySetParticipant.objects.create(study_set=self.study_set, user=self.friend)
        self.client = APIClient()
        self.client.force_authenticate(self.owner)
        self.base = f"/api/study-sets/{self.study_set.pk}/"
        self.url = f"{self.base}leaderboard/"

    def completed_attempt(self, user, correct, total, study_set=None):
        from django.utils import timezone

        completed_at = timezone.now()
        return QuizAttempt.objects.create(
            study_set=study_set or self.study_set, user=user,
            requested_format=QuizAttempt.Format.MULTIPLE_CHOICE,
            requested_count=total or 1, requested_difficulty=Question.Difficulty.BALANCED,
            status=QuizAttempt.Status.COMPLETED, correct_count=correct, total_count=total,
            started_at=completed_at, completed_at=completed_at,
        )

    def test_best_attempt_ties_zero_score_and_private_fields(self):
        self.completed_attempt(self.owner, 1, 2)
        self.completed_attempt(self.owner, 2, 2)
        self.completed_attempt(self.owner, 0, 2)  # A later worse score cannot replace the best.
        self.completed_attempt(self.friend, 1, 1)
        self.completed_attempt(self.friend, 3, 3)  # Longer equal score represents the learner.
        StudySetParticipant.objects.create(study_set=self.study_set, user=self.outsider)
        self.completed_attempt(self.outsider, 0, 2)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        entries = response.data["entries"]
        self.assertEqual(response.data["participant_count"], 3)
        self.assertEqual([entry["rank"] for entry in entries], [1, 1, 3])
        self.assertEqual([entry["username"] for entry in entries], [
            self.owner.username, self.friend.username, self.outsider.username,
        ])
        self.assertEqual([entry["completed_attempts"] for entry in entries], [3, 2, 1])
        self.assertEqual([entry["total_count"] for entry in entries], [2, 3, 2])
        self.assertEqual([entry["is_me"] for entry in entries], [True, False, False])
        self.assertEqual(set(entries[0]), {
            "rank", "username", "is_me", "score_percent", "correct_count", "total_count",
            "completed_attempts", "completed_at",
        })
        self.client.force_authenticate(self.friend)
        friend_entries = self.client.get(self.url).data["entries"]
        self.assertEqual([entry["is_me"] for entry in friend_entries], [False, True, False])

    def test_access_requires_authentication_and_membership(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get(self.url).status_code, 401)
        self.client.force_authenticate(self.outsider)
        self.assertEqual(self.client.get(self.url).status_code, 404)
        self.completed_attempt(self.friend, 1, 1)
        StudySetParticipant.objects.filter(study_set=self.study_set, user=self.friend).delete()
        self.client.force_authenticate(self.friend)
        self.assertEqual(self.client.get(self.url).status_code, 404)
        self.client.force_authenticate(self.owner)
        self.assertEqual(self.client.get(self.url).data["entries"], [])

    def test_empty_in_progress_other_sets_and_challenges_are_excluded(self):
        from .models import QuizChallenge

        self.assertEqual(self.client.get(self.url).data, {"entries": [], "participant_count": 0})
        QuizAttempt.objects.create(
            study_set=self.study_set, user=self.owner, requested_format=QuizAttempt.Format.MIXED,
            requested_count=1, requested_difficulty=Question.Difficulty.BALANCED,
        )
        self.completed_attempt(self.owner, 0, 0)
        other_set = StudySet.objects.create(owner=self.owner, subject=self.study_set.subject, title="Other")
        self.completed_attempt(self.owner, 1, 1, study_set=other_set)
        challenger = self.completed_attempt(self.owner, 1, 1)
        opponent = self.completed_attempt(self.friend, 1, 1)
        QuizChallenge.objects.create(
            study_set=self.study_set, challenger=self.owner, opponent=self.friend,
            questions=[{"prompt": "Cell?"}], challenger_attempt=challenger, opponent_attempt=opponent,
        )
        self.assertEqual(self.client.get(self.url).data["entries"], [])
        self.completed_attempt(self.friend, 1, 2)
        self.assertEqual(self.client.get(self.url).data["entries"][0]["score_percent"], 50)

    def test_exact_ratios_determine_rank_before_display_rounding(self):
        self.completed_attempt(self.owner, 33, 50)
        self.completed_attempt(self.friend, 2, 3)
        entries = self.client.get(self.url).data["entries"]
        self.assertEqual([entry["username"] for entry in entries], [self.friend.username, self.owner.username])
        self.assertEqual([entry["rank"] for entry in entries], [1, 2])
        self.assertEqual([entry["score_percent"] for entry in entries], [66.67, 66])

    def test_join_answer_finish_publishes_score_and_code_revocation_keeps_access(self):
        question = Question.objects.create(
            study_set=self.study_set, prompt="What is a cell?", options=["Unit of life", "Atom"],
            correct_index=0, explanation="Cells are units of life.",
            question_type=Question.Type.MULTIPLE_CHOICE, difficulty=Question.Difficulty.BALANCED,
        )
        code = self.client.post(f"{self.base}share-code/").data["code"]
        self.client.force_authenticate(self.outsider)
        self.assertEqual(self.client.post("/api/study-sets/join/", {"code": code}).status_code, 200)
        attempt = self.client.post(f"{self.base}quiz-attempts/", {
            "format": "multiple_choice", "count": 1, "difficulty": 2,
        }).data
        self.assertEqual(self.client.get(self.url).data["entries"], [])
        answer_url = f"{self.base}quiz-attempts/{attempt['id']}/answer/"
        self.assertEqual(self.client.post(answer_url, {
            "question_id": attempt["questions"][0]["id"], "selected_index": question.correct_index,
        }).status_code, 200)
        self.assertEqual(self.client.post(f"{self.base}quiz-attempts/{attempt['id']}/finish/").status_code, 200)
        entry = self.client.get(self.url).data["entries"][0]
        self.assertEqual((entry["rank"], entry["score_percent"], entry["is_me"]), (1, 100, True))
        self.client.force_authenticate(self.owner)
        self.assertEqual(self.client.delete(f"{self.base}share-code/").status_code, 204)
        self.client.force_authenticate(self.outsider)
        self.assertEqual(self.client.get(self.url).status_code, 200)
