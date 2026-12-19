from django.conf import settings

from .demo_content import DEMO_POSTS


def get_published_posts(category=None, limit=None):

    # Temporary development content.
    # Replace with published database records
    # during the CMS integration module.

    posts = list(DEMO_POSTS) if settings.DEBUG else []

    if category:
        posts = [
            post for post in posts
            if post["category"] == category
        ]

    if limit is not None:
        posts = posts[:limit]

    return posts