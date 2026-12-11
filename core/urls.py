from django.urls import path

from . import views


app_name = "core"


urlpatterns = [

    path(
        "",
        views.home,
        name="home",
    ),

    path(
        "services/<slug:slug>/",
        views.service_detail,
        name="service_detail",
    ),

    path(
        "privacy-policy/",
        views.privacy_policy,
        name="privacy_policy",
    ),
    path(
        "preview/about/",
        views.about_preview,
        name="about_preview",
    ),
    path(
        "preview/process/",
        views.process_preview,
        name="process_preview",
    ),
    path(
        "preview/coverage/",
        views.coverage_preview,
        name="coverage_preview",
    ),
    path(
        "preview/quote/",
        views.quote_preview,
        name="quote_preview",
    ),
    path(
        "quote/success/",
        views.quote_success,
        name="quote_success"
    ),
    
]