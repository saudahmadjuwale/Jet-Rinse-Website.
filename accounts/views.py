import hashlib

from django.contrib.auth import login, logout
from django.core.cache import cache
from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import (
    require_http_methods,
    require_POST,
)

from .forms import OwnerLoginForm


MAX_LOGIN_ATTEMPTS = 5

LOGIN_LOCKOUT_SECONDS = 15 * 60

REMEMBER_ME_SECONDS = 14 * 24 * 60 * 60


def get_login_cache_key(request):

    username = request.POST.get(
        "username", ""
    ).strip().lower()[:150]

    ip_address = request.META.get(
        "REMOTE_ADDR", "unknown"
    )

    identifier = f"{ip_address}:{username}"

    identifier_hash = hashlib.sha256(
        identifier.encode("utf-8")
    ).hexdigest()

    return f"cms-login:{identifier_hash}"


@never_cache
@csrf_protect
@require_http_methods(["GET", "POST"])
def owner_login(request):

    if (
        request.user.is_authenticated
        and request.user.is_active
        and request.user.is_superuser
    ):

        return redirect("dashboard:index")


    form = OwnerLoginForm(request=request)

    login_error = None

    if request.method == "POST":

        cache_key = get_login_cache_key(request)

        attempts = cache.get(cache_key, 0)

        if attempts >= MAX_LOGIN_ATTEMPTS:

            login_error = (
                "Too many unsuccessful login attempts. "
                "Please try again later."
            )

            form = OwnerLoginForm(
                request=request
            )

        else:

            form = OwnerLoginForm(
                request=request,
                data=request.POST,
            )

            if form.is_valid():

                user = form.get_user()

                login(request, user)

                cache.delete(cache_key)

                if form.cleaned_data.get(
                    "remember_me"
                ):

                    request.session.set_expiry(
                        REMEMBER_ME_SECONDS
                    )

                else:

                    request.session.set_expiry(0)

                return redirect("dashboard:index")

            else:

                if not cache.add(
                    cache_key,
                    1,
                    LOGIN_LOCKOUT_SECONDS,
                ):

                    try:

                        cache.incr(cache_key)

                    except ValueError:

                        cache.set(
                            cache_key,
                            1,
                            LOGIN_LOCKOUT_SECONDS,
                        )

                login_error = (
                    "Invalid username or password."
                )

    response = render(
        request,
        "accounts/login.html",
        {
            "form": form,
            "login_error": login_error,
        },
    )

    response["X-Robots-Tag"] = "noindex, nofollow"

    return response


@never_cache
@csrf_protect
@require_POST
def owner_logout(request):

    logout(request)

    return redirect("accounts:login")