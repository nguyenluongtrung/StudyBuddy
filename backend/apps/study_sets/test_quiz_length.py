from types import SimpleNamespace
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from apps.subjects.models import Subject
from .models import Question, QuizAttempt, StudyMaterial, StudySet, StudySetParticipant


@patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"})
class QuizLengthTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="quiz-owner", password="test-password")
        subject = Subject.objects.create(owner=self.user, name="Biology")
        self.study_set = StudySet.objects.create(owner=self.user, subject=subject, title="Cells")
        StudyMaterial.objects.create(
            study_set=self.study_set, title="Notes", kind="text", content="Cells are the basic unit of life.",
        )
        for index in range(5):
            Question.objects.create(
                study_set=self.study_set, prompt=f"Saved question {index}", question_type="multiple_choice",
                difficulty=2, options=["Cell", "Atom", "Organ", "Tissue"], correct_index=0,
                explanation="Cells are the basic unit of life.",
            )
        self.client = APIClient()
        self.client.force_authenticate(self.user)
        self.url = f"/api/study-sets/{self.study_set.pk}/quiz-attempts/"

    def output(self, count):
        return SimpleNamespace(parsed={
            "flashcards": [],
            "questions": [
                {"question": f"Extra question {index}", "answers": ["Cell", "Atom", "Organ", "Tissue"],
                 "correct": 0, "explanation": "Cells are the basic unit of life."}
                for index in range(count)
            ],
        })

    @patch("apps.study_sets.generation.genai.Client")
    def test_requested_length_is_exact_in_all_formats(self, client):
        for count in (5, 10, 15):
            for quiz_format in ("multiple_choice", "true_false", "mixed"):
                with self.subTest(count=count, quiz_format=quiz_format):
                    client.reset_mock()
                    client.return_value.models.generate_content.return_value = self.output(count - 5)
                    response = self.client.post(self.url, {"format": quiz_format, "count": count, "difficulty": 3})
                    self.assertEqual(response.status_code, 201, response.data)
                    self.assertEqual(response.data["count"], count)
                    self.assertEqual(len(response.data["questions"]), count)
                    self.assertNotIn("correct_index", str(response.data["questions"]))
                    attempt = QuizAttempt.objects.get(pk=response.data["id"])
                    self.assertEqual(attempt.items.filter(question=None).count(), count - 5)
                    self.assertEqual(self.study_set.questions.count(), 5)
                    self.assertEqual(client.call_count, int(count > 5))

    @patch("apps.study_sets.generation.genai.Client")
    def test_invalid_generation_never_creates_a_short_attempt(self, client):
        invalid_outputs = [self.output(4), self.output(6), self.output(5), self.output(5)]
        invalid_outputs[2].parsed["questions"][0]["question"] = "Saved question 0"
        invalid_outputs[3].parsed["questions"][0]["answers"] = ["Same"] * 4
        for output in invalid_outputs:
            with self.subTest(output=output):
                client.return_value.models.generate_content.return_value = output
                response = self.client.post(self.url, {"format": "mixed", "count": 10, "difficulty": 2})
                self.assertEqual(response.status_code, 502)
                self.assertFalse(QuizAttempt.objects.exists())
        client.return_value.models.generate_content.side_effect = RuntimeError("Provider unavailable")
        self.assertEqual(self.client.post(self.url, {"format": "mixed", "count": 10, "difficulty": 2}).status_code, 502)
        self.assertFalse(QuizAttempt.objects.exists())

    @patch("apps.study_sets.generation.genai.Client")
    def test_shared_participant_gets_private_questions_without_modifying_bank(self, client):
        friend = get_user_model().objects.create_user(username="quiz-friend", password="test-password")
        StudySetParticipant.objects.create(study_set=self.study_set, user=friend)
        self.client.force_authenticate(friend)
        client.return_value.models.generate_content.return_value = self.output(5)
        response = self.client.post(self.url, {"format": "mixed", "count": 10, "difficulty": 2})
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(len(response.data["questions"]), 10)
        self.assertEqual(self.study_set.questions.count(), 5)
        self.client.force_authenticate(self.user)
        self.assertEqual(self.client.get(f"{self.url}{response.data['id']}/").status_code, 404)
