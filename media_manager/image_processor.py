
import warnings

from dataclasses import dataclass
from io import BytesIO
from pathlib import Path

from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile

from PIL import Image, ImageOps, UnidentifiedImageError

from .constants import (
    ALLOWED_IMAGE_FORMATS,
    MAX_IMAGE_SIZE,
    MAX_IMAGE_PIXELS,
    MAX_IMAGE_DIMENSIONS,
    IMAGE_QUALITY_LEVELS,
    TARGET_IMAGE_SIZE,
    MAX_OPTIMISED_IMAGE_SIZE,
)


# ==================================================
# PROCESSED IMAGE RESULT
# ==================================================

@dataclass
class ProcessedImage:

    file: ContentFile

    original_filename: str

    original_size: int

    file_size: int

    width: int

    height: int


# ==================================================
# IMAGE PROCESSOR
# ==================================================

def process_image(uploaded_file):

    original_filename = Path(
        uploaded_file.name
    ).name[:255]

    original_size = uploaded_file.size


    # 01. VALIDATE FILE SIZE

    if original_size <= 0:

        raise ValidationError(
            "The uploaded image is empty."
        )

    if original_size > MAX_IMAGE_SIZE:

        raise ValidationError(
            "Each photograph must be smaller than 10 MiB."
        )


    try:

        uploaded_file.seek(0)

        with warnings.catch_warnings():

            warnings.simplefilter(
                "error",
                Image.DecompressionBombWarning
            )


            # 02. VALIDATE ACTUAL IMAGE CONTENT

            with Image.open(uploaded_file) as source:

                if source.format not in ALLOWED_IMAGE_FORMATS:

                    raise ValidationError(
                        "Please upload a JPEG, PNG or WebP image."
                    )

                width, height = source.size

                if width * height > MAX_IMAGE_PIXELS:

                    raise ValidationError(
                        "This photograph has an unsupported resolution."
                    )

                if getattr(source, "is_animated", False):

                    raise ValidationError(
                        "Animated images are not supported."
                    )

                source.verify()


            # 03. REOPEN VERIFIED IMAGE

            uploaded_file.seek(0)

            with Image.open(uploaded_file) as source:

                image = ImageOps.exif_transpose(source)

                image.thumbnail(
                    MAX_IMAGE_DIMENSIONS,
                    Image.Resampling.LANCZOS
                )


                # 04. HANDLE TRANSPARENT IMAGES

                if (
                    image.mode in ("RGBA", "LA")
                    or "transparency" in image.info
                ):

                    rgba = image.convert("RGBA")

                    background = Image.new(
                        "RGB",
                        rgba.size,
                        "#ffffff"
                    )

                    background.paste(
                        rgba,
                        mask=rgba.getchannel("A")
                    )

                    image = background

                else:

                    image = image.convert("RGB")


                # 05. REMOVE SOURCE METADATA

                clean_image = Image.new(
                    "RGB",
                    image.size
                )

                clean_image.paste(image)


                # 06. OPTIMISE AS WEBP

                final_data = None

                for quality in IMAGE_QUALITY_LEVELS:

                    output = BytesIO()

                    clean_image.save(
                        output,
                        format="WEBP",
                        quality=quality,
                        method=4
                    )

                    final_data = output.getvalue()

                    if len(final_data) <= TARGET_IMAGE_SIZE:

                        break


                # 07. CHECK FINAL SIZE

                if len(final_data) > MAX_OPTIMISED_IMAGE_SIZE:

                    raise ValidationError(
                        "This photograph could not be "
                        "optimised sufficiently. "
                        "Please upload a smaller image."
                    )


                # 08. RETURN PROCESSED RESULT

                return ProcessedImage(

                    file=ContentFile(
                        final_data,
                        name="photo.webp"
                    ),

                    original_filename=original_filename,

                    original_size=original_size,

                    file_size=len(final_data),

                    width=clean_image.width,

                    height=clean_image.height,

                )


    except ValidationError:

        raise

    except (
        UnidentifiedImageError,
        Image.DecompressionBombError,
        Image.DecompressionBombWarning,
        OSError,
        ValueError,
        SyntaxError,
        EOFError,
    ):

        raise ValidationError(
            "This file is not a valid or supported photograph."
        )

    finally:

        uploaded_file.seek(0)
