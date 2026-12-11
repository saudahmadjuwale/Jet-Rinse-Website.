from pathlib import Path
from PIL import Image, ImageOps


BASE_DIR = Path(__file__).resolve().parent.parent
IMAGE_DIR = BASE_DIR / "static" / "images" / "services"

SERVICES = [
    "roof-cleaning",
    "driveway-patio-cleaning",
    "render-cleaning",
    "gutter-cleaning",
]

total_original = 0
total_optimised = 0

for service in SERVICES:

    source = IMAGE_DIR / f"{service}.png"

    if not source.exists():
        raise FileNotFoundError(f"Missing image: {source}")

    original_size = source.stat().st_size
    total_original += original_size

    with Image.open(source) as original:

        image = ImageOps.exif_transpose(original)
        image = image.convert("RGB")

        variants = [
            ("small", (480, 320), 83),
            ("large", (960, 640), 85),
        ]

        for suffix, dimensions, quality in variants:

            output = IMAGE_DIR / f"{service}-{suffix}.webp"

            resized = ImageOps.fit(
                image,
                dimensions,
                method=Image.Resampling.LANCZOS,
            )

            resized.save(
                output,
                format="WEBP",
                quality=quality,
                method=6,
            )

            size = output.stat().st_size
            total_optimised += size

            print(f"Created: {output.name} | {size / 1024:.2f} KB")


print("\nImage optimisation completed successfully!")
print(f"Original storage: {total_original / 1024**2:.2f} MB")
print(f"Optimised storage: {total_optimised / 1024**2:.2f} MB")
print(f"Storage saved: {(1 - total_optimised / total_original) * 100:.2f}%")