from django.db import models

from .validators import (

    normalise_phone,

    validate_phone,

    validate_instagram_url,

    validate_facebook_url,

    validate_tiktok_url,

)


class BusinessSettings(models.Model):

    # ==================================================
    # SINGLE BUSINESS RECORD
    # ==================================================

    id = models.PositiveSmallIntegerField(

        primary_key=True,

        default=1,

        editable=False,

    )


    # ==================================================
    # BUSINESS CONTACT INFORMATION
    # ==================================================

    phone = models.CharField(

        max_length=25,

        default="07949 562102",

        validators=[validate_phone],

        verbose_name="Business phone number",

    )

    email = models.EmailField(

        default="info@jetandrinse.co.uk",

        verbose_name="Business email address",

    )

    whatsapp_number = models.CharField(

        max_length=25,

        blank=True,

        default="07949 562102",

        validators=[validate_phone],

        verbose_name="WhatsApp number",

    )

    address = models.TextField(

        max_length=500,

        default=(
            "71–75 Shelton Street, "
            "Covent Garden, London, WC2H 9JQ"
        ),

        verbose_name="Company address",

    )


    # ==================================================
    # INSTAGRAM
    # ==================================================

    instagram_handle = models.CharField(

        max_length=100,

        blank=True,

        default="@jetandrinse",

    )

    instagram_url = models.URLField(

        max_length=500,

        blank=True,

        default=(
            "https://www.instagram.com/jetandrinse/"
        ),

        validators=[validate_instagram_url],

    )


    # ==================================================
    # FACEBOOK
    # ==================================================

    facebook_handle = models.CharField(

        max_length=100,

        blank=True,

        default="",

    )

    facebook_url = models.URLField(

        max_length=500,

        blank=True,

        default="",

        validators=[validate_facebook_url],

    )


    # ==================================================
    # TIKTOK
    # ==================================================

    tiktok_handle = models.CharField(

        max_length=100,

        blank=True,

        default="",

    )

    tiktok_url = models.URLField(

        max_length=500,

        blank=True,

        default="",

        validators=[validate_tiktok_url],

    )


    # ==================================================
    # EMAIL NOTIFICATION PREFERENCES
    # ==================================================

    notify_owner = models.BooleanField(

        default=True,

        verbose_name="Notify owner about new enquiries",

    )

    notification_email = models.EmailField(

        blank=True,

        default="info@jetandrinse.co.uk",

        verbose_name="Notification recipient email",

    )

    acknowledge_customer = models.BooleanField(

        default=True,

        verbose_name="Send customer acknowledgement",

    )


    # ==================================================
    # TIMESTAMPS
    # ==================================================

    updated_at = models.DateTimeField(

        auto_now=True,

    )


    class Meta:

        verbose_name = "Business settings"

        verbose_name_plural = "Business settings"

        constraints = [

            models.CheckConstraint(

                condition=models.Q(id=1),

                name="single_business_settings_record",

            ),

        ]


    def __str__(self):

        return "Jet & Rinse Ltd — Business Settings"


    def save(self, *args, **kwargs):

        self.pk = 1

        super().save(*args, **kwargs)


    # ==================================================
    # PUBLIC BUSINESS INFORMATION
    # ==================================================

    @property

    def phone_href(self):

        return "tel:" + normalise_phone(
            self.phone
        )


    @property

    def email_href(self):

        return "mailto:" + self.email


    @property

    def whatsapp_url(self):

        if not self.whatsapp_number:
            return ""

        number = normalise_phone(
            self.whatsapp_number
        )

        return (
            "https://wa.me/"
            + number.lstrip("+")
        )


    @property

    def social_accounts(self):

        platforms = [

            {

                "platform": "instagram",

                "name": "Instagram",

                "handle": self.instagram_handle,

                "url": self.instagram_url,

            },

            {

                "platform": "facebook",

                "name": "Facebook",

                "handle": self.facebook_handle,

                "url": self.facebook_url,

            },

            {

                "platform": "tiktok",

                "name": "TikTok",

                "handle": self.tiktok_handle,

                "url": self.tiktok_url,

            },

        ]

        return [

            platform

            for platform in platforms

            if (

                platform["handle"].strip()

                and platform["url"].strip()

            )

        ]


    @property

    def has_social_accounts(self):

        return bool(self.social_accounts)