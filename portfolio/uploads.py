from io import BytesIO
from pathlib import Path

from PIL import Image, ImageOps, UnidentifiedImageError

from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile


MAX_MEDIA_ITEMS = 8
MAX_ADDITIONAL_PHOTOS = 5

MAX_IMAGE_SIZE = 10 * 1024 * 1024
MAX_VIDEO_SIZE = 25 * 1024 * 1024
MAX_POST_SIZE = 100 * 1024 * 1024

MAX_IMAGE_PIXELS = 40_000_000
MAX_IMAGE_DIMENSION = 1920

IMAGE_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".webp"
}

VIDEO_EXTENSIONS = {
    ".mp4", ".webm"
}


def prepare_image(upload):

    if upload.size > MAX_IMAGE_SIZE:

        raise ValidationError(
            "Each photograph must be under 10 MB."
        )

    try:

        upload.seek(0)

        with Image.open(upload) as image:

            if image.format not in {
                "JPEG", "PNG", "WEBP"
            }:

                raise ValidationError(
                    "Unsupported image format."
                )

            if (
                image.width * image.height
                > MAX_IMAGE_PIXELS
            ):

                raise ValidationError(
                    "Image resolution is too large."
                )

            if getattr(image, "is_animated", False):

                raise ValidationError(
                    "Animated images are not supported."
                )

            image = ImageOps.exif_transpose(image)

            image = image.convert(
                "RGBA" if "A" in image.getbands()
                else "RGB"
            )

            image.thumbnail(
                (
                    MAX_IMAGE_DIMENSION,
                    MAX_IMAGE_DIMENSION,
                ),
                Image.Resampling.LANCZOS,
            )

            output = BytesIO()

            image.save(
                output,
                format="WEBP",
                quality=82,
                method=4,
            )

            return ContentFile(
                output.getvalue(),
                name="image.webp",
            )

    except (
        UnidentifiedImageError,
        OSError,
        Image.DecompressionBombError,
    ):

        raise ValidationError(
            "The uploaded photograph is invalid."
        )


def prepare_video(upload, extension):

    if upload.size > MAX_VIDEO_SIZE:

        raise ValidationError(
            "The video must be under 25 MB."
        )

    upload.seek(0)

    header = upload.read(32)

    upload.seek(0)

    if extension == ".mp4":

        valid = (
            len(header) >= 12
            and header[4:8] == b"ftyp"
        )

    else:

        valid = header.startswith(
            b"\x1a\x45\xdf\xa3"
        )

    if not valid:

        raise ValidationError(
            "Invalid video file."
        )

    return upload


def prepare_upload(upload, role="photo"):

    extension = Path(
        upload.name
    ).suffix.lower()

    original_filename = Path(
        upload.name
    ).name[:255]

    if role == "video":

        if extension not in VIDEO_EXTENSIONS:

            raise ValidationError(
                "Please select an MP4 or WebM video."
            )

        file = prepare_video(
            upload,
            extension,
        )

        media_type = "video"

        filename = f"video{extension}"

    elif role in {"before", "after", "photo"}:

        if extension not in IMAGE_EXTENSIONS:

            raise ValidationError(
                "Photographs must be JPG, PNG or WebP."
            )

        file = prepare_image(upload)

        media_type = "image"

        filename = "image.webp"

    else:

        raise ValidationError(
            "Invalid media role."
        )

    return {

        "file": file,

        "filename": filename,

        "media_type": media_type,

        "media_role": role,

        "original_filename": original_filename,

        "file_size": file.size,

    }