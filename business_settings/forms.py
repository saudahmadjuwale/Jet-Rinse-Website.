from django import forms

from django.contrib.auth.forms import PasswordChangeForm

from .models import BusinessSettings

from .validators import normalise_phone


class BusinessInformationForm(forms.ModelForm):

    class Meta:

        model = BusinessSettings

        fields = [

            "phone",

            "email",

            "whatsapp_number",

            "address",

            "instagram_handle",

            "instagram_url",

            "facebook_handle",

            "facebook_url",

            "tiktok_handle",

            "tiktok_url",

        ]

        widgets = {

            "address": forms.Textarea(

                attrs={"rows": 3},

            ),

        }

        labels = {

            "instagram_handle": "Instagram handle",

            "instagram_url": "Instagram profile URL",

            "facebook_handle": "Facebook name or handle",

            "facebook_url": "Facebook profile URL",

            "tiktok_handle": "TikTok handle",

            "tiktok_url": "TikTok profile URL",

        }


    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        placeholders = {

            "phone": "07949 562102",

            "email": "info@jetandrinse.co.uk",

            "whatsapp_number": "07949 562102",

            "instagram_handle": "@username",

            "instagram_url": "https://www.instagram.com/username/",

            "facebook_handle": "Business page name",

            "facebook_url": "https://www.facebook.com/username/",

            "tiktok_handle": "@username",

            "tiktok_url": "https://www.tiktok.com/@username",

        }

        for name, field in self.fields.items():

            field.widget.attrs.update({

                "class": "bs-input",

            })

            if name in placeholders:

                field.widget.attrs["placeholder"] = (
                    placeholders[name]
                )


    def clean_phone(self):

        value = self.cleaned_data["phone"].strip()

        normalise_phone(value)

        return value


    def clean_whatsapp_number(self):

        value = self.cleaned_data[
            "whatsapp_number"
        ].strip()

        if value:

            normalise_phone(value)

        return value


    def clean(self):

        cleaned_data = super().clean()

        for platform in [

            "instagram",

            "facebook",

            "tiktok",

        ]:

            handle_field = f"{platform}_handle"

            url_field = f"{platform}_url"

            handle = cleaned_data.get(
                handle_field, ""
            ).strip()

            url = cleaned_data.get(
                url_field, ""
            ).strip()


            if handle and not url:

                if url_field not in self.errors:

                    self.add_error(

                        url_field,

                        "Enter the profile URL or "
                        "leave both fields empty.",

                    )


            elif url and not handle:

                if handle_field not in self.errors:

                    self.add_error(

                        handle_field,

                        "Enter the account name or "
                        "handle.",

                    )

        return cleaned_data


# ==================================================
# EMAIL NOTIFICATION SETTINGS
# ==================================================

class NotificationSettingsForm(forms.ModelForm):

    class Meta:

        model = BusinessSettings

        fields = [

            "notify_owner",

            "notification_email",

            "acknowledge_customer",

        ]


    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields[
            "notification_email"
        ].widget.attrs.update({

            "class": "bs-input",

            "placeholder": "info@jetandrinse.co.uk",

        })

        for name in [

            "notify_owner",

            "acknowledge_customer",

        ]:

            self.fields[name].widget.attrs.update({

                "class": "bs-switch-input",

            })


    def clean(self):

        cleaned_data = super().clean()

        if (

            cleaned_data.get("notify_owner")

            and not cleaned_data.get(
                "notification_email"
            )

            and "notification_email" not in self.errors

        ):

            self.add_error(

                "notification_email",

                "Enter the email address that should "
                "receive new enquiry notifications.",

            )

        return cleaned_data

# ==================================================
# OWNER PASSWORD CHANGE
# ==================================================

class OwnerPasswordChangeForm(PasswordChangeForm):

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        placeholders = {

            "old_password": "Enter current password",

            "new_password1": "Enter new password",

            "new_password2": "Confirm new password",

        }

        for name, field in self.fields.items():

            field.widget.attrs.update({

                "class": "bs-input",

                "placeholder": placeholders[name],

            })

    def clean_new_password1(self):

        new_password = self.cleaned_data.get(
            "new_password1"
        )

        if new_password and self.user.check_password(
            new_password
        ):

            raise forms.ValidationError(
                "Your new password must be different "
                "from your current password.",
                code="password_reused",
            )

        return new_password