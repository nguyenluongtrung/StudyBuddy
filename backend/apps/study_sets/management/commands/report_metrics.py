import json

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db.models import Count, Max

from apps.study_sets.models import (
    FlashcardReviewSession,
    QuizAttempt,
    QuizChallenge,
    StudySet,
    StudySetParticipant,
)


def collect_metrics():
    user_model = get_user_model()
    users_total = user_model.objects.count()
    users_with_study_sets = StudySet.objects.values("owner_id").distinct().count()
    study_sets_total = StudySet.objects.count()
    study_sets_per_user_avg = (
        round(study_sets_total / users_with_study_sets, 2) if users_with_study_sets else 0
    )
    study_sets_per_user_max = (
        StudySet.objects.values("owner_id")
        .annotate(set_count=Count("id"))
        .aggregate(max_sets=Max("set_count"))["max_sets"]
        or 0
    )

    return {
        "users_total": users_total,
        "users_with_study_sets": users_with_study_sets,
        "study_sets_total": study_sets_total,
        "study_sets_per_user_avg": study_sets_per_user_avg,
        "study_sets_per_user_max": study_sets_per_user_max,
        "share_codes_created": StudySet.objects.filter(share_code__isnull=False).count(),
        "share_codes_used": StudySetParticipant.objects.values("study_set_id").distinct().count(),
        "share_joins_total": StudySetParticipant.objects.count(),
        "challenges_created": QuizChallenge.objects.count(),
        "challenges_completed": QuizChallenge.objects.filter(
            challenger_attempt__status=QuizAttempt.Status.COMPLETED,
            opponent_attempt__status=QuizAttempt.Status.COMPLETED,
        ).count(),
        "quiz_attempts_total": QuizAttempt.objects.count(),
        "quiz_attempts_completed": QuizAttempt.objects.filter(
            status=QuizAttempt.Status.COMPLETED
        ).count(),
        "flashcard_sessions_total": FlashcardReviewSession.objects.count(),
        "flashcard_sessions_completed": FlashcardReviewSession.objects.filter(
            completed_at__isnull=False
        ).count(),
    }


SECTIONS = (
    ("Users", ("users_total", "users_with_study_sets")),
    (
        "Study sets",
        ("study_sets_total", "study_sets_per_user_avg", "study_sets_per_user_max"),
    ),
    ("Sharing", ("share_codes_created", "share_codes_used", "share_joins_total")),
    ("Challenges", ("challenges_created", "challenges_completed")),
    (
        "Activity",
        (
            "quiz_attempts_total",
            "quiz_attempts_completed",
            "flashcard_sessions_total",
            "flashcard_sessions_completed",
        ),
    ),
)


class Command(BaseCommand):
    help = "Report usage metrics for users, study sets, sharing, challenges, and activity."

    def add_arguments(self, parser):
        parser.add_argument("--json", action="store_true", help="Output metrics as JSON.")

    def handle(self, *args, **options):
        metrics = collect_metrics()
        if options["json"]:
            self.stdout.write(json.dumps(metrics, indent=2))
            return

        for heading, keys in SECTIONS:
            self.stdout.write(heading)
            for key in keys:
                self.stdout.write(f"  {key}: {metrics[key]}")
