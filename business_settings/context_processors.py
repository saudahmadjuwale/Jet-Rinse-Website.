import re

from core.business import BUSINESS
from .services import get_business_settings


def international_phone(value):

    if not value:
        return ""

    number = re.sub(
        r"[^\d+]",
        "",
        value,
    )

    if number.startswith("00"):
        number = "+" + number[2:]

    elif number.startswith("0"):
        number = "+44" + number[1:]

    if not re.fullmatch(
        r"\+[1-9][0-9]{6,14}",
        number,
    ):
        return ""

    return number


def get_public_business():

    settings = get_business_settings()

    telephone = international_phone(
        settings.phone
    )

    whatsapp = international_phone(
        settings.whatsapp_number
    )

    whatsapp_url = (
        f"https://wa.me/{whatsapp.lstrip('+')}"
        if whatsapp
        else ""
    )

    social_accounts = []

    socials = {
        "instagram": "",
        "facebook": "",
        "tiktok": "",
    }

    platforms = [
        (
            "instagram",
            "Instagram",
            settings.instagram_handle,
            settings.instagram_url,
        ),
        (
            "facebook",
            "Facebook",
            settings.facebook_handle,
            settings.facebook_url,
        ),
        (
            "tiktok",
            "TikTok",
            settings.tiktok_handle,
            settings.tiktok_url,
        ),
    ]

    for platform, label, handle, url in platforms:

        if handle and url:

            socials[platform] = url

            social_accounts.append({
                "platform": platform,
                "label": label,
                "handle": handle,
                "url": url,
            })

    return {

        **BUSINESS,

        "company_name": BUSINESS["legal_name"],

        "phone": settings.phone,

        "phone_link": telephone,

        "phone_url": (
            f"tel:{telephone}"
            if telephone
            else ""
        ),

        "email": settings.email,

        "email_url": (
            f"mailto:{settings.email}"
            if settings.email
            else ""
        ),

        "address": settings.address,

        "registered_office": settings.address,

        "whatsapp_number": settings.whatsapp_number,

        "whatsapp": whatsapp_url,

        "whatsapp_url": whatsapp_url,

        "instagram_handle": settings.instagram_handle,

        "instagram_url": socials["instagram"],

        "facebook_handle": settings.facebook_handle,

        "facebook_url": socials["facebook"],

        "tiktok_handle": settings.tiktok_handle,

        "tiktok_url": socials["tiktok"],

        "socials": socials,

        "social_accounts": social_accounts,

    }


def business_information(request):

    if not hasattr(request, "_public_business"):

        request._public_business = get_public_business()

    return {
        "business": request._public_business,
    }