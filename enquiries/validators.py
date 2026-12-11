import re

from django.core.exceptions import ValidationError


# ==================================================
# CUSTOMER NAME
# ==================================================

def normalise_name(value):

    value = " ".join(value.split())

    if len(value) < 2:
        raise ValidationError(
            "Please enter your full name."
        )

    if not any(character.isalpha() for character in value):
        raise ValidationError(
            "Please enter a valid name."
        )

    return value


# ==================================================
# UK PHONE NUMBER
# ==================================================

def normalise_phone(value):

    value = re.sub(r"[\s().-]", "", value)

    if value.startswith("0044"):

        value = "+44" + value[4:]

    elif value.startswith("0"):

        value = "+44" + value[1:]

    if not re.fullmatch(r"\+44[1-9]\d{8,9}", value):

        raise ValidationError(
            "Please enter a valid UK phone number."
        )

    return value


# ==================================================
# UK POSTCODE
# ==================================================

def normalise_postcode(value):

    value = re.sub(
        r"\s+",
        "",
        value.upper()
    )

    pattern = (
        r"(?:GIR0AA|"
        r"[A-Z]{1,2}\d[A-Z\d]?\d[A-Z]{2})"
    )

    if not re.fullmatch(pattern, value):

        raise ValidationError(
            "Please enter a valid UK postcode."
        )

    return f"{value[:-3]} {value[-3:]}"