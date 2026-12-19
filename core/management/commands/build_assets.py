from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from rcssmin import cssmin


class Command(BaseCommand):

    help = "Build optimised Jet & Rinse website assets."

    CSS_BUNDLES = {

        "home.min.css": [

            # Global styles
            "base.css",
            "header.css",
            "footer.css",
            "floating.css",

            # Global refinements
            "site-polish.css",
            "motion.css",

            # Homepage styles
            "home.css",
            "services.css",
            "portfolio.css",
            "process.css",
            "reviews.css",
            "areas.css",
            "faq.css",
            "quote.css",

            # Gallery and video player
            "project-gallery.css",
            "video-player.css",

        ],

    }


    def handle(self, *args, **options):

        css_directory = (
            Path(settings.BASE_DIR)
            / "static"
            / "css"
        )

        self.stdout.write("Building website assets...\n")

        total_original = 0
        total_optimised = 0

        for output_name, source_files in self.CSS_BUNDLES.items():

            contents = []
            original_size = 0

            for filename in source_files:

                source_path = css_directory / filename

                if not source_path.is_file():

                    raise CommandError(
                        f"Missing stylesheet: {source_path}"
                    )

                content = source_path.read_text(
                    encoding="utf-8-sig"
                )

                # CSS imports require separate handling
                # to preserve their original behaviour.

                if "@import" in content.lower():

                    raise CommandError(
                        f"Check @import rules in {filename} "
                        "before combining this stylesheet."
                    )

                original_size += len(
                    content.encode("utf-8")
                )

                contents.append(content)

                self.stdout.write(
                    f"  Added: {filename}"
                )

            combined = "\n\n".join(contents)

            optimised = cssmin(combined)

            output_path = css_directory / output_name

            output_path.write_text(
                optimised,
                encoding="utf-8"
            )

            optimised_size = output_path.stat().st_size

            savings = original_size - optimised_size

            percentage = (
                savings / original_size * 100
                if original_size
                else 0
            )

            total_original += original_size
            total_optimised += optimised_size

            self.stdout.write(
                self.style.SUCCESS(
                    f"\nCreated: {output_name}"
                )
            )

            self.stdout.write(
                f"Original: {original_size / 1024:.2f} KiB"
            )

            self.stdout.write(
                f"Optimised: {optimised_size / 1024:.2f} KiB"
            )

            self.stdout.write(
                f"Saved: {savings / 1024:.2f} KiB"
                f" ({percentage:.1f}%)\n"
            )

        self.stdout.write(
            self.style.SUCCESS(
                "Asset build completed successfully."
            )
        )