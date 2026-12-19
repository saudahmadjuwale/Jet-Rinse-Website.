import re

from urllib.parse import urlsplit

from django.core.exceptions import ValidationError


def normalise_phone(value):

    value = (value or "").strip()

    if not value:
        return ""

    value = re.sub(
        r"[\s().-]",
        "",
        value,
    )

    if not re.fullmatch(
        r"\+?[0-9]{7,15}",
        value,
    ):

        raise ValidationError(
            "Enter a valid telephone number."
        )

    if value.startswith("00"):

        value = "+" + value[2:]

    elif re.fullmatch(
        r"0[1-9][0-9]{9}",
        value,
    ):

        value = "+44" + value[1:]

    if not re.fullmatch(
        r"\+[1-9][0-9]{6,14}",
        value,
    ):

        raise ValidationError(
            "Enter a UK number or an international "
            "number beginning with +."
        )

    return value


def validate_phone(value):

    normalise_phone(value)


def validate_social_url(value, allowed_hosts):

    if not value:
        return

    try:

        parsed = urlsplit(value)

        hostname = (
            parsed.hostname or ""
        ).lower()

        valid = (

            parsed.scheme == "https"

            and hostname in allowed_hosts

            and not parsed.username

            and not parsed.password

            and parsed.port in (None, 443)

            and parsed.path.strip("/") != ""

        )

    except ValueError:

        valid = False

    if not valid:

        raise ValidationError(
            "Enter a valid HTTPS profile URL "
            "for this social media platform."
        )


def validate_instagram_url(value):

    validate_social_url(

        value,

        {
            "instagram.com",
            "www.instagram.com",
        },

    )


def validate_facebook_url(value):

    validate_social_url(

        value,

        {
            "facebook.com",
            "www.facebook.com",
            "m.facebook.com",
        },

    )


def validate_tiktok_url(value):

    validate_social_url(

        value,

        {
            "tiktok.com",
            "www.tiktok.com",
        },

    )