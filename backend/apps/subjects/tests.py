from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Subject


class SubjectAPITests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        user_model = get_user_model()
        cls.student = user_model.objects.create_user(username="student")
        cls.classmate = user_model.objects.create_user(username="classmate")
        cls.own_subject = Subject.objects.create(owner=cls.student, name="Math")
        cls.other_subject = Subject.objects.create(owner=cls.classmate, name="Biology")

    def setUp(self):
        self.client.force_authenticate(user=self.student)
        self.list_url = reverse("subject-list")

    def test_create_subject_assigns_authenticated_owner(self):
        response = self.client.post(
            self.list_url,
            {"name": "Chemistry", "color": "#123456"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        subject = Subject.objects.get(pk=response.data["id"])
        self.assertEqual(subject.owner_id, self.student.pk)
        self.assertEqual(subject.name, "Chemistry")
        self.assertEqual(subject.color, "#123456")

    def test_list_shows_only_subjects_owned_by_authenticated_user(self):
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([subject["id"] for subject in response.data], [self.own_subject.pk])

    def test_retrieve_allows_own_subject_and_hides_other_users_subject(self):
        own_response = self.client.get(reverse("subject-detail", args=[self.own_subject.pk]))
        other_response = self.client.get(reverse("subject-detail", args=[self.other_subject.pk]))

        self.assertEqual(own_response.status_code, status.HTTP_200_OK)
        self.assertEqual(own_response.data["id"], self.own_subject.pk)
        self.assertEqual(other_response.status_code, status.HTTP_404_NOT_FOUND)

    def test_list_requires_authentication(self):
        self.client.force_authenticate(user=None)

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
