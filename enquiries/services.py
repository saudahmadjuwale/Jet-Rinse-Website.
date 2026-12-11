
import logging

from django.core.exceptions import ValidationError
from django.db import transaction

from media_manager.constants import (
    MAX_ENQUIRY_PHOTOS,
    MAX_TOTAL_UPLOAD_SIZE,
)

from media_manager.image_processor import process_image

from .models import EnquiryPhoto


logger = logging.getLogger(__name__)


# ==================================================
# VALIDATE AND PROCESS UPLOADED PHOTOS
# ==================================================

def prepare_enquiry_photos(uploaded_files):

    uploaded_files = list(uploaded_files)

    if len(uploaded_files) > MAX_ENQUIRY_PHOTOS:

        raise ValidationError(
            f"You can upload up to "
            f"{MAX_ENQUIRY_PHOTOS} photographs."
        )


    total_size = sum(
        uploaded_file.size
        for uploaded_file in uploaded_files
    )

    if total_size > MAX_TOTAL_UPLOAD_SIZE:

        raise ValidationError(
            "The combined photographs must not "
            "exceed 30 MiB."
        )


    processed_photos = []

    for uploaded_file in uploaded_files:

        processed = process_image(uploaded_file)

        processed_photos.append(processed)


    return processed_photos


# ==================================================
# CREATE ENQUIRY WITH PRIVATE PHOTOS
# ==================================================

def create_enquiry_with_photos(
    enquiry,
    processed_photos
):

    stored_files = []

    try:

        enquiry.full_clean()

        # Save physical files before opening
        # the database transaction.

        photo_records = []

        for processed in processed_photos:

            photo = EnquiryPhoto(

                enquiry=enquiry,

                original_filename=(
                    processed.original_filename
                ),

                original_size=processed.original_size,

                file_size=processed.file_size,

                width=processed.width,

                height=processed.height,

            )


            photo.image.save(

                processed.file.name,

                processed.file,

                save=False

            )


            stored_files.append(
                (
                    photo.image.storage,
                    photo.image.name
                )
            )

            photo_records.append(photo)


        # Keep the SQLite transaction short.

        with transaction.atomic():

            enquiry.save()

            for photo in photo_records:

                photo.enquiry = enquiry

                photo.save()


        return enquiry


    except Exception:

        # Remove files already stored if
        # database persistence fails.

        for storage, filename in stored_files:

            try:

                storage.delete(filename)

            except OSError:

                logger.exception(
                    "Failed to clean up an enquiry photo."
                )

        raise
