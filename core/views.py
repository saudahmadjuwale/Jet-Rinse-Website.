from django.http import Http404
from django.shortcuts import render, redirect
from django.views.decorators.http import require_safe
from django.conf import settings
from django.urls import reverse

from .services import SERVICES
from .faqs import get_faqs

from portfolio.services import get_published_posts
from enquiries.forms import EnquiryForm
from enquiries.utils import get_initial_service

from business_settings.context_processors import (
    business_information,
)


# ==================================================
# HOMEPAGE
# ==================================================

def render_home(request, quote_form=None):

    if quote_form is None:

        quote_form = EnquiryForm(

            initial={
                "service": get_initial_service(request),
            }

        )

    business = business_information(request)["business"]

    response = render(

        request,

        "website/home.html",

        {

            "services": SERVICES,

            "work_posts": get_published_posts(
                limit=3
            ),

            "quote_form": quote_form,

            "faqs": get_faqs(business),

        },

    )

    response["Cache-Control"] = "no-store"

    return response


@require_safe
def home(request):

    return render_home(request)


# ==================================================
# SERVICE DETAILS
# ==================================================

@require_safe
# ==================================================
# SERVICE DETAILS
# ==================================================

@require_safe
def service_detail(request, slug):

    service = next(

        (
            item for item in SERVICES
            if item["slug"] == slug
        ),

        None,

    )

    if service is None:

        raise Http404("Service not found.")

    related_services = [

        item for item in SERVICES

        if item["slug"] != slug

    ]

    response = render(

        request,

        "website/service_detail.html",

        {

            "service": service,

            "related_services": related_services,

            "work_posts": get_published_posts(

                category=slug,

                limit=3,

            ),

        },

    )

    response["Cache-Control"] = "no-store"

    return response


# ==================================================
# PRIVACY POLICY
# ==================================================

@require_safe
def privacy_policy(request):

    return render(

        request,

        "website/privacy_policy.html",

    )


# ==================================================
# DEVELOPMENT PREVIEWS
# ==================================================

@require_safe
def about_preview(request):

    if not settings.DEBUG:

        raise Http404()

    return render(

        request,

        "website/about_preview.html",

    )


@require_safe
def process_preview(request):

    if not settings.DEBUG:

        raise Http404()

    return render(

        request,

        "website/process_preview.html",

    )


@require_safe
def coverage_preview(request):

    if not settings.DEBUG:

        raise Http404()

    return render(

        request,

        "website/coverage_preview.html",

    )


@require_safe
def quote_preview(request):

    if not settings.DEBUG:

        raise Http404()

    quote_form = EnquiryForm(

        initial={
            "service": get_initial_service(request)
        }

    )

    return render(

        request,

        "website/quote_preview.html",

        {

            "quote_form": quote_form,

        },

    )


# ==================================================
# QUOTE SUCCESS
# ==================================================

@require_safe
def quote_success(request):

    reference = request.session.get(
        "last_enquiry_reference"
    )

    if not reference:

        return redirect(

            reverse("core:home") + "#quote"

        )

    response = render(

        request,

        "website/quote_success.html",

        {

            "reference": reference,

        },

    )

    response["Cache-Control"] = "no-store"

    response["X-Robots-Tag"] = (
        "noindex, nofollow"
    )

    return response