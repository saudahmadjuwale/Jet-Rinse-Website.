from functools import wraps

from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect


def owner_required(view_function):

    @wraps(view_function)
    def wrapper(request, *args, **kwargs):

        if not request.user.is_authenticated:

            return redirect("accounts:login")

        if (
            not request.user.is_active
            or not request.user.is_superuser
        ):

            raise PermissionDenied(
                "You do not have access to this workspace."
            )

        return view_function(
            request,
            *args,
            **kwargs,
        )

    return wrapper