from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied


def superuser_required(view_func):

    @wraps(view_func)
    def wrapped_view(request, *args, **kwargs):

        if not request.user.is_authenticated:

            return redirect_to_login(
                request.get_full_path()
            )

        if not (
            request.user.is_active
            and request.user.is_superuser
        ):

            raise PermissionDenied(
                "You do not have permission "
                "to access this area."
            )

        return view_func(
            request,
            *args,
            **kwargs
        )

    return wrapped_view