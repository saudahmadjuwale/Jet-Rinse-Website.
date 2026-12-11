from django import forms
from django.core.exceptions import ValidationError

from media_manager.constants import (
    MAX_IMAGE_SIZE,
    MAX_ENQUIRY_PHOTOS,
    MAX_TOTAL_UPLOAD_SIZE,
)


class MultipleFileInput(forms.ClearableFileInput):

    allow_multiple_selected = True


class MultiplePhotoField(forms.FileField):

    widget = MultipleFileInput

    def clean(self, data, initial=None):

        if not data:

            if self.required:
                raise ValidationError(
                    "Please upload a photograph."
                )

            return []

        if not isinstance(data, (list, tuple)):
            data = [data]

        if len(data) > MAX_ENQUIRY_PHOTOS:

            raise ValidationError(
                f"You can upload a maximum of "
                f"{MAX_ENQUIRY_PHOTOS} photographs."
            )

        clean_file = super().clean

        files = [
            clean_file(file, initial)
            for file in data
        ]

        total_size = sum(
            file.size for file in files
        )

        if total_size > MAX_TOTAL_UPLOAD_SIZE:

            raise ValidationError(
                "The combined photographs must "
                "not exceed 30 MiB."
            )

        for file in files:

            if file.size > MAX_IMAGE_SIZE:

                raise ValidationError(
                    "Each photograph must be "
                    "10 MiB or smaller."
                )

        return files