import json
from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from apps.subjects.models import Subject

from .models import (
    FlashcardReviewSession,
    Question,
    QuizAttempt,
    QuizChallenge,
    StudySet,
    StudySetParticipant,
)


class ReportMetricsCommandTests(TestCase):
    def _run_command(self, *args):
        out = StringIO()
        call_command("report_metrics", *args, stdout=out)
        return out.getvalue()

    def test_empty_database_json(self):
        payload = json.loads(self._run_command("--json"))
        self.assertEqual(
            payload,
            {
                "users_total": 0,
                "users_with_study_sets": 0,
                "study_sets_total": 0,
                "study_sets_per_user_avg": 0,
                "study_sets_per_user_max": 0,
                "share_codes_created": 0,
                "share_codes_used": 0,
                "share_joins_total": 0,
                "challenges_created": 0,
                "challenges_completed": 0,
                "quiz_attempts_total": 0,
                "quiz_attempts_completed": 0,
                "flashcard_sessions_total": 0,
                "flashcard_sessions_completed": 0,
            },
        )

    def test_sample_data_metrics_and_text_output(self):
        now = timezone.now()
        user_model = get_user_model()
        user_a = user_model.objects.create_user(username="alice", password="test-password")
        user_b = user_model.objects.create_user(username="bob", password="test-password")
        user_c = user_model.objects.create_user(username="charlie", password="test-password")

        subject_a = Subject.objects.create(owner=user_a, name="Biology")
        subject_b = Subject.objects.create(owner=user_b, name="Chemistry")

        shared_set = StudySet.objects.create(
            owner=user_a, subject=subject_a, title="Cells", share_code="CELLS123"
        )
        StudySet.objects.create(owner=user_a, subject=subject_a, title="Genetics")
        StudySet.objects.create(owner=user_b, subject=subject_b, title="Atoms")

        StudySetParticipant.objects.create(study_set=shared_set, user=user_b)
        StudySetParticipant.objects.create(study_set=shared_set, user=user_c)

        attempt_a1 = QuizAttempt.objects.create(
            study_set=shared_set,
            user=user_a,
            requested_format=QuizAttempt.Format.MULTIPLE_CHOICE,
            requested_count=1,
            requested_difficulty=Question.Difficulty.FUNDAMENTAL,
            status=QuizAttempt.Status.COMPLETED,
            started_at=now,
            completed_at=now,
        )
        attempt_b1 = QuizAttempt.objects.create(
            study_set=shared_set,
            user=user_b,
            requested_format=QuizAttempt.Format.MULTIPLE_CHOICE,
            requested_count=1,
            requested_difficulty=Question.Difficulty.FUNDAMENTAL,
            status=QuizAttempt.Status.COMPLETED,
            started_at=now,
            completed_at=now,
        )
        attempt_a2 = QuizAttempt.objects.create(
            study_set=shared_set,
            user=user_a,
            requested_format=QuizAttempt.Format.MULTIPLE_CHOICE,
            requested_count=1,
            requested_difficulty=Question.Difficulty.FUNDAMENTAL,
            status=QuizAttempt.Status.COMPLETED,
            started_at=now,
            completed_at=now,
        )
        attempt_c1 = QuizAttempt.objects.create(
            study_set=shared_set,
            user=user_c,
            requested_format=QuizAttempt.Format.MULTIPLE_CHOICE,
            requested_count=1,
            requested_difficulty=Question.Difficulty.FUNDAMENTAL,
            started_at=now,
        )

        QuizChallenge.objects.create(
            study_set=shared_set,
            challenger=user_a,
            opponent=user_b,
            questions=[{"prompt": "Sample question"}],
            challenger_attempt=attempt_a1,
            opponent_attempt=attempt_b1,
        )
        QuizChallenge.objects.create(
            study_set=shared_set,
            challenger=user_a,
            opponent=user_c,
            questions=[{"prompt": "Sample question"}],
            challenger_attempt=attempt_a2,
            opponent_attempt=attempt_c1,
        )

        FlashcardReviewSession.objects.create(
            study_set=shared_set,
            user=user_a,
            started_at=now,
            completed_at=now,
        )
        FlashcardReviewSession.objects.create(
            study_set=shared_set,
            user=user_b,
            started_at=now,
        )

        payload = json.loads(self._run_command("--json"))
        self.assertEqual(
            payload,
            {
                "users_total": 3,
                "users_with_study_sets": 2,
                "study_sets_total": 3,
                "study_sets_per_user_avg": 1.5,
                "study_sets_per_user_max": 2,
                "share_codes_created": 1,
                "share_codes_used": 1,
                "share_joins_total": 2,
                "challenges_created": 2,
                "challenges_completed": 1,
                "quiz_attempts_total": 4,
                "quiz_attempts_completed": 3,
                "flashcard_sessions_total": 2,
                "flashcard_sessions_completed": 1,
            },
        )

        text_output = self._run_command()
        for heading in ("Users", "Study sets", "Sharing", "Challenges", "Activity"):
            self.assertIn(heading, text_output)
        for username in ("alice", "bob", "charlie"):
            self.assertNotIn(username, text_output)
