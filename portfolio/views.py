from django.shortcuts import render
from django.views.decorators.http import require_safe

from core.services import SERVICES

from .services import get_published_posts


@require_safe
def work_list(request):

    valid_categories = {
        service["slug"]
        for service in SERVICES
    }

    selected_category = request.GET.get(
        "service", ""
    )

    if selected_category not in valid_categories:
        selected_category = ""

    posts = get_published_posts(
        category=selected_category or None
    )

    return render(
        request,
        "website/our_work.html",
        {
            "work_posts": posts,
            "categories": SERVICES,
            "selected_category": selected_category,
        },
    )