from django.test import TestCase

# Create your tests here.
from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.test import RequestFactory, TestCase

from .decorators import superuser_required


User = get_user_model()


@superuser_required
def protected_view(request):

    return HttpResponse("Access granted")


class SuperuserAccessTests(TestCase):

    def setUp(self):

        self.factory = RequestFactory()

        self.owner = User.objects.create_superuser(
            username="testowner",
            password="TestOwnerPassword123!"
        )

        self.regular_user = User.objects.create_user(
            username="testuser",
            password="TestUserPassword123!"
        )

    def test_superuser_can_access(self):

        request = self.factory.get("/cms/")
        request.user = self.owner

        response = protected_view(request)

        self.assertEqual(response.status_code, 200)

    def test_regular_user_is_denied(self):

        request = self.factory.get("/cms/")
        request.user = self.regular_user

        with self.assertRaises(PermissionDenied):

            protected_view(request)

    def test_anonymous_user_is_redirected(self):

        request = self.factory.get("/cms/")
        request.user = AnonymousUser()

        response = protected_view(request)

        self.assertEqual(response.status_code, 302)

        self.assertIn("/cms/login/", response.url)

    def test_inactive_superuser_is_denied(self):

        self.owner.is_active = False
        self.owner.save()

        request = self.factory.get("/cms/")
        request.user = self.owner

        with self.assertRaises(PermissionDenied):

            protected_view(request)