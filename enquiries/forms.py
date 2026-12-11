
from django import forms

from .models import Enquiry
from .fields import MultiplePhotoField
import uuid
from .validators import (
    normalise_name,
    normalise_phone,
    normalise_postcode,
)


class EnquiryForm(forms.ModelForm):
    submission_token = forms.UUIDField(
        widget=forms.HiddenInput(),
        required=True,
        initial=uuid.uuid4,
        error_messages={
            "required": (
                "Your enquiry session is missing. "
                "Please refresh the page and try again."
            ),
            "invalid": (
                "Your enquiry session is invalid. "
                "Please refresh the page and try again."
            ),
        },
    )
    # Multiple photograph uploads

    photos = MultiplePhotoField(
        required=False,
        label="Photos of your property",
    )

    # Privacy policy acknowledgement

    privacy_acknowledged = forms.BooleanField(

        required=True,

        label=(
            "I have read and understood "
            "the privacy policy."
        ),

        error_messages={
            "required": (
                "Please acknowledge our privacy policy."
            )
        },

    )

    # Honeypot spam protection

    website = forms.CharField(

        required=False,

        label="Leave this field empty",

        widget=forms.TextInput(
            attrs={
                "autocomplete": "off",
                "tabindex": "-1",
            }
        ),

    )


    class Meta:

        model = Enquiry

        # Only expose customer-editable fields.

        fields = [

            "full_name",
            "phone",
            "email",
            "postcode",
            "service",
            "message",

        ]

        widgets = {

            "full_name": forms.TextInput(
                attrs={
                    "placeholder": "Your full name",
                    "autocomplete": "name",
                    "maxlength": "120",
                }
            ),

            "phone": forms.TextInput(
                attrs={
                    "type": "tel",
                    "placeholder": "Your phone number",
                    "autocomplete": "tel",
                }
            ),

            "email": forms.EmailInput(
                attrs={
                    "placeholder": "you@example.com",
                    "autocomplete": "email",
                }
            ),

            "postcode": forms.TextInput(
                attrs={
                    "placeholder": "e.g. AL10 9AB",
                    "autocomplete": "postal-code",
                    "maxlength": "10",
                }
            ),

            "service": forms.RadioSelect(),

            "message": forms.Textarea(
                attrs={
                    "placeholder": (
                        "Tell us a little about "
                        "what needs cleaning..."
                    ),
                    "rows": 2,
                    "maxlength": "2000",
                }
            ),

        }


    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        for field_name, field in self.fields.items():

            if field_name in (
                "photos",
                "privacy_acknowledged",
                "website",
                "service",
            ):
                continue

            field.widget.attrs["class"] = "form-control"

        self.fields["photos"].widget.attrs.update({

            "accept": ".jpg,.jpeg,.png,.webp",

            "id": "quote-photos",

        })

        self.fields["service"].choices = (
            Enquiry.Service.choices
        )
        self.fields["message"].widget.attrs["id"] = "quote-message"

        self.fields["privacy_acknowledged"].widget.attrs.update({
            "class": "quote-checkbox",
        })


    def clean_full_name(self):

        return normalise_name(
            self.cleaned_data["full_name"]
        )


    def clean_phone(self):

        return normalise_phone(
            self.cleaned_data["phone"]
        )


    def clean_email(self):

        return self.cleaned_data["email"].strip()


    def clean_postcode(self):

        return normalise_postcode(
            self.cleaned_data["postcode"]
        )


    def clean_message(self):

        return self.cleaned_data.get(
            "message", ""
        ).strip()


    def clean(self):

        cleaned_data = super().clean()

        if cleaned_data.get("website"):

            raise forms.ValidationError(
                "Unable to submit your enquiry. "
                "Please try again."
            )

        return cleaned_data
