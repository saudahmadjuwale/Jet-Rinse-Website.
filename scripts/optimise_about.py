from pathlib import Path
from PIL import Image, ImageOps


BASE_DIR = Path(__file__).resolve().parent.parent

IMAGE_DIR = BASE_DIR / "static" / "images" / "about"

SOURCE = IMAGE_DIR / "about-original.png"


if not SOURCE.is_file():
    raise FileNotFoundError(f"Image not found: {SOURCE}")


variants = [
    ("about-small.png", (600, 750), 83),
    ("about-large.png", (1000, 1250), 85),
]


original_size = SOURCE.stat().st_size
total_size = 0


with Image.open(SOURCE) as original:

    image = ImageOps.exif_transpose(original)
    image = image.convert("RGB")

    for filename, dimensions, quality in variants:

        output = IMAGE_DIR / filename

        resized = ImageOps.fit(
            image,
            dimensions,
            method=Image.Resampling.LANCZOS,
        )
        resized.save(
            output,
            format="png",
            quality=quality,
            method=6,
        )

        size = output.stat().st_size

        total_size += size

        print(f"Created: {filename}")
        print(f"Size: {size / 1024:.2f} KB")


print("\nOptimisation completed successfully.")

print(f"Original: {original_size / 1024:.2f} KB")

print(f"Optimised: {total_size / 1024:.2f} KB")

print(
    f"Storage reduction: "
    f"{(1 - total_size / original_size) * 100:.2f}%"
)