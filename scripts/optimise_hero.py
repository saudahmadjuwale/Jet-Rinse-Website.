from pathlib import Path

from PIL import Image, ImageOps


BASE_DIR = Path(__file__).resolve().parent.parent

IMAGE_DIR = BASE_DIR / "static" / "images" / "hero"

SOURCE_IMAGE = IMAGE_DIR / "hero-original.jpg"


def optimise_image(image, filename, size, quality):

    output = IMAGE_DIR / filename

    resized = ImageOps.fit(
        image,
        size,
        method=Image.Resampling.LANCZOS,
        centering=(0.65, 0.5),
    )

    resized.save(
        output,
        format="WEBP",
        quality=quality,
        method=6,
    )

    file_size = output.stat().st_size

    print(
        f"{filename}: "
        f"{resized.width} x {resized.height} | "
        f"{file_size / 1024:.2f} KB"
    )

    return file_size


def main():

    if not SOURCE_IMAGE.is_file():

        print(
            "Hero image not found. "
            "Add hero-original.jpg first."
        )

        return

    original_size = SOURCE_IMAGE.stat().st_size

    print(
        f"Original image: "
        f"{original_size / 1024:.2f} KB"
    )

    with Image.open(SOURCE_IMAGE) as source:

        image = ImageOps.exif_transpose(source)

        image = image.convert("RGB")

        desktop_size = optimise_image(
            image,
            "hero-desktop.webp",
            (1920, 1080),
            85,
        )

        tablet_size = optimise_image(
            image,
            "hero-tablet.webp",
            (1200, 900),
            84,
        )

        mobile_size = optimise_image(
            image,
            "hero-mobile.webp",
            (800, 1000),
            83,
        )

    total_size = (
        desktop_size
        + tablet_size
        + mobile_size
    )

    saving = (
        1 - total_size / original_size
    ) * 100

    print("\nOptimisation complete.")

    print(
        f"Combined optimised storage: "
        f"{total_size / 1024:.2f} KB"
    )

    print(
        f"Storage reduction: {saving:.2f}%"
    )


if __name__ == "__main__":

    main()