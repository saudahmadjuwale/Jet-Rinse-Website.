from uuid import uuid4
from pathlib import Path

from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.db import models

from core.services import SERVICES


def portfolio_storage():

    return FileSystemStorage(
        location=settings.PRIVATE_MEDIA_ROOT / "portfolio"
    )


def portfolio_upload_path(instance, filename):

    extension = Path(filename).suffix.lower()

    return (
        f"posts/{instance.post_id}/"
        f"{uuid4().hex}{extension}"
    )


SERVICE_CHOICES = [
    (service["slug"], service["name"])
    for service in SERVICES
]


class PortfolioPost(models.Model):

    class Status(models.TextChoices):

        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"

    title = models.CharField(max_length=150)

    caption = models.TextField(max_length=3000)

    category = models.CharField(
        max_length=100,
        choices=SERVICE_CHOICES,
        db_index=True,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
        db_index=True,
    )

    permission_confirmed = models.BooleanField(
        default=False
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="portfolio_posts",
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    published_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    class Meta:

        ordering = ["-created_at", "-pk"]

    def __str__(self):

        return self.title

    @property
    def before_media(self):

        return next(
            (
                item for item in self.media.all()
                if item.effective_role == "before"
            ),
            None,
        )

    @property
    def after_media(self):

        return next(
            (
                item for item in self.media.all()
                if item.effective_role == "after"
            ),
            None,
        )

    @property
    def additional_photos(self):

        return [
            item for item in self.media.all()
            if item.effective_role == "photo"
        ]

    @property
    def project_video(self):

        return next(
            (
                item for item in self.media.all()
                if item.effective_role == "video"
            ),
            None,
        )

    @property
    def cover_media(self):

        photos = self.additional_photos

        return (
            self.after_media
            or (photos[0] if photos else None)
            or self.before_media
            or self.project_video
        )

    @property
    def gallery_slides(self):

        slides = []

        before = self.before_media

        after = self.after_media

        if before and after:

            slides.append({
                "kind": "comparison",
                "before": before,
                "after": after,
            })

        for photo in self.additional_photos:

            slides.append({
                "kind": "image",
                "media": photo,
            })

        for item in self.media.all():

            if item.effective_role == "video":

                slides.append({
                    "kind": "video",
                    "media": item,
                })

        return slides


class PortfolioMedia(models.Model):

    class MediaType(models.TextChoices):

        IMAGE = "image", "Image"
        VIDEO = "video", "Video"

    class MediaRole(models.TextChoices):

        BEFORE = "before", "Before photograph"

        AFTER = "after", "After photograph"

        PHOTO = "photo", "Additional photograph"

        VIDEO = "video", "Project video"

    post = models.ForeignKey(
        PortfolioPost,
        on_delete=models.CASCADE,
        related_name="media",
    )

    file = models.FileField(
        storage=portfolio_storage,
        upload_to=portfolio_upload_path,
        max_length=255,
    )

    media_type = models.CharField(
        max_length=10,
        choices=MediaType.choices,
    )

    media_role = models.CharField(
        max_length=10,
        choices=MediaRole.choices,
        default="",
        blank=True,
    )

    original_filename = models.CharField(
        max_length=255
    )

    file_size = models.PositiveBigIntegerField(
        default=0
    )

    display_order = models.PositiveIntegerField(
        default=0
    )

    is_cover = models.BooleanField(
        default=False
    )

    uploaded_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:

        ordering = ["display_order", "pk"]

        constraints = [

            models.UniqueConstraint(
                fields=["post", "media_role"],
                condition=models.Q(
                    media_role__in=[
                        "before",
                        "after",
                        "video",
                    ]
                ),
                name="portfolio_unique_media_slot",
            ),

        ]

    def __str__(self):

        return self.original_filename

    @property
    def effective_role(self):

        if self.media_role:

            return self.media_role

        if self.media_type == self.MediaType.VIDEO:

            return self.MediaRole.VIDEO

        return self.MediaRole.PHOTO