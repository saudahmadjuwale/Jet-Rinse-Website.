from django.contrib import messages

from django.contrib.auth import update_session_auth_hash

from django.shortcuts import redirect, render

from django.urls import reverse

from django.views.decorators.cache import never_cache

from django.views.decorators.http import require_http_methods

from accounts.decorators import owner_required

from .forms import (

    BusinessInformationForm,

    NotificationSettingsForm,

    OwnerPasswordChangeForm,

)

from .services import get_business_settings


def protect_response(response):

    response["X-Robots-Tag"] = (
        "noindex, nofollow, noarchive"
    )

    response["Cache-Control"] = (
        "private, no-store"
    )

    return response


# ==================================================
# BUSINESS SETTINGS
# ==================================================

@never_cache
@owner_required
@require_http_methods(["GET", "POST"])
def settings_index(request):

    settings = get_business_settings()

    active_tab = request.GET.get(
        "tab", "business"
    )

    if active_tab not in {

        "business",

        "notifications",

    }:

        active_tab = "business"


    business_form = BusinessInformationForm(

        instance=settings,

    )

    notification_form = NotificationSettingsForm(

        instance=settings,

    )


    if request.method == "POST":

        section = request.POST.get("section")


        # BUSINESS INFORMATION

        if section == "business":

            active_tab = "business"

            business_form = BusinessInformationForm(

                request.POST,

                instance=settings,

            )

            if business_form.is_valid():

                updated = business_form.save(

                    commit=False,

                )

                updated.save(

                    update_fields=[

                        *BusinessInformationForm.Meta.fields,

                        "updated_at",

                    ],

                )

                messages.success(

                    request,

                    "Business information updated successfully.",

                )

                return redirect(

                    "business_settings:index"

                )


        # NOTIFICATION PREFERENCES

        elif section == "notifications":

            active_tab = "notifications"

            notification_form = NotificationSettingsForm(

                request.POST,

                instance=settings,

            )

            if notification_form.is_valid():

                updated = notification_form.save(

                    commit=False,

                )

                updated.save(

                    update_fields=[

                        *NotificationSettingsForm.Meta.fields,

                        "updated_at",

                    ],

                )

                messages.success(

                    request,

                    "Email notification preferences saved.",

                )

                return redirect(

                    reverse("business_settings:index")

                    + "?tab=notifications"

                )


        else:

            messages.error(

                request,

                "Invalid settings request.",

            )

            return redirect(

                "business_settings:index"

            )


    settings.refresh_from_db()

    response = render(

        request,

        "business_settings/index.html",

        {

            "settings": settings,

            "business_form": business_form,

            "notification_form": notification_form,

            "active_tab": active_tab,

        },

    )

    return protect_response(response)


# ==================================================
# ACCOUNT SECURITY
# ==================================================

@never_cache
@owner_required
@require_http_methods(["GET", "POST"])
def change_password(request):

    form = OwnerPasswordChangeForm(

        user=request.user,

        data=(

            request.POST

            if request.method == "POST"

            else None

        ),

    )


    if request.method == "POST":

        if form.is_valid():

            user = form.save()

            update_session_auth_hash(

                request,

                user,

            )

            messages.success(

                request,

                "Your password has been updated successfully.",

            )

            return redirect(

                "business_settings:password"

            )


    response = render(

        request,

        "business_settings/password.html",

        {

            "form": form,

        },

    )

    return protect_response(response)