from django.core.cache import cache
from django.utils.crypto import salted_hmac

from .constants import (
    MAX_SUBMISSION_ATTEMPTS,
    SUBMISSION_WINDOW,
)


def get_client_identifier(request):

    return request.META.get(
        "REMOTE_ADDR"
    ) or "unknown"


def get_rate_limit_key(request):

    identifier = get_client_identifier(request)

    identifier_hash = salted_hmac(
        "jet-rinse-enquiry-rate-limit",
        identifier,
        algorithm="sha256",
    ).hexdigest()

    return f"jr:enquiries:rate:{identifier_hash}"


def is_submission_allowed(request):

    key = get_rate_limit_key(request)

    created = cache.add(
        key,
        1,
        timeout=SUBMISSION_WINDOW
    )

    if created:
        return True

    try:

        attempts = cache.incr(key)

    except ValueError:

        # The key may have expired between
        # the add and increment operations.

        if cache.add(
            key,
            1,
            timeout=SUBMISSION_WINDOW
        ):
            return True

        try:
            attempts = cache.incr(key)

        except ValueError:
            return False

    return attempts <= MAX_SUBMISSION_ATTEMPTS