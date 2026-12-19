from pathlib import Path

from PIL import Image, ImageOps


BASE_DIR = Path(__file__).resolve().parent

IMAGE_DIR = BASE_DIR / "static" / "images" / "about"

SOURCE = IMAGE_DIR / "about-large.png"


def optimise_about_image():

    if not SOURCE.exists():

        print(f"Source image not found: {SOURCE}")

        return

    original_size = SOURCE.stat().st_size

    variants = [
        ("about-small.webp", 480, 82),
        ("about-medium.webp", 720, 84),
        ("about-large.webp", 1000, 85),
    ]

    print("\nOptimising About Us image...\n")

    with Image.open(SOURCE) as original:

        original = ImageOps.exif_transpose(original)

        original = original.convert("RGB")

        for filename, width, quality in variants:

            height = round(
                original.height * width / original.width
            )

            resized = original.resize(
                (width, height),
                Image.Resampling.LANCZOS
            )

            output = IMAGE_DIR / filename

            resized.save(
                output,
                format="WEBP",
                quality=quality,
                method=6
            )

            new_size = output.stat().st_size

            savings = (
                1 - new_size / original_size
            ) * 100

            print(f"Created: {filename}")
            print(f"Dimensions: {width} x {height}")
            print(f"Size: {new_size / 1024:.2f} KiB")
            print(f"Reduction: {savings:.1f}%")
            print("-" * 40)

    print("\nImage optimisation completed.")
    print("Original PNG preserved.")


if __name__ == "__main__":

    optimise_about_image()