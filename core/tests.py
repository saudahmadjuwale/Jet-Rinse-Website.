from django.contrib.staticfiles import finders
from django.db import connection
from django.test import TestCase
from django.urls import reverse


class CoreFoundationTests(TestCase):

    def test_homepage_loads(self):

        response = self.client.get(
            reverse("core:home")
        )

        self.assertEqual(response.status_code, 200)

    def test_homepage_template(self):

        response = self.client.get(
            reverse("core:home")
        )

        self.assertTemplateUsed(
            response,
            "website/home.html"
        )

    def test_business_context(self):

        response = self.client.get(
            reverse("core:home")
        )

        self.assertEqual(
            response.context["business"]["company_number"],
            "17596630"
        )

    def test_stylesheet_exists(self):

        self.assertIsNotNone(
            finders.find("css/base.css")
        )

    def test_javascript_exists(self):

        self.assertIsNotNone(
            finders.find("js/main.js")
        )

    def test_sqlite_database(self):

        self.assertEqual(
            connection.vendor,
            "sqlite"
        )

    def test_development_noindex(self):

        response = self.client.get(
            reverse("core:home")
        )

        self.assertContains(
            response,
            'content="noindex, nofollow"'
        )

    def test_invalid_post_request(self):

        response = self.client.post(
            reverse("core:home")
        )

        self.assertEqual(
            response.status_code,
            405
        )