import uuid

from pathlib import Path

from django.conf import settings
from django.db import models
from django.core.validators import MinValueValidator

from media_manager.storage import PrivateMediaStorage


# ==================================================
# REFERENCE GENERATOR
# ==================================================

def generate_reference():

    return f"JR-{uuid.uuid4().hex[:16].upper()}"


# ==================================================
# PRIVATE IMAGE PATH
# ==================================================

def enquiry_photo_path(instance, filename):

    extension = Path(filename).suffix.lower()

    unique_name = f"{uuid.uuid4().hex}{extension}"

    return (
        f"enquiries/"
        f"{instance.enquiry.reference}/"
        f"{unique_name}"
    )


# ==================================================
# ENQUIRY MODEL
# ==================================================

class Enquiry(models.Model):

    class Service(models.TextChoices):

        ROOF = "roof-cleaning", "Roof cleaning"

        DRIVEWAY_PATIO = (
            "driveway-patio-cleaning",
            "Driveways & patios"
        )

        RENDER = "render-cleaning", "Render cleaning"

        GUTTER = "gutter-cleaning", "Gutter cleaning"

        MULTIPLE = (
            "multiple-services",
            "Multiple services"
        )

        OTHER = "other", "Not sure / Other"


    class Status(models.TextChoices):

        NEW = "new", "New"

        CONTACTED = "contacted", "Contacted"

        QUOTED = "quoted", "Quoted"

        BOOKED = "booked", "Booked"

        COMPLETED = "completed", "Completed"

        CLOSED = "closed", "Closed"


    # Identification

    reference = models.CharField(
        max_length=24,
        unique=True,
        default=generate_reference,
        editable=False,
    )

    submission_id = models.UUIDField(
        unique=True,
        null=True,
        blank=True,
        editable=False,
    )


    # Customer details

    full_name = models.CharField(
        max_length=120
    )

    phone = models.CharField(
        max_length=25
    )

    email = models.EmailField(
        max_length=254
    )

    postcode = models.CharField(
        max_length=10
    )

    privacy_acknowledged_at = models.DateTimeField(
        null=True,
        blank=True,
    )


    # Service requirements

    service = models.CharField(
        max_length=40,
        choices=Service.choices,
    )

    message = models.TextField(
        max_length=2000,
        blank=True,
    )


    # Owner management

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.NEW,
        db_index=True,
    )

    quoted_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[
            MinValueValidator(0)
        ],
    )

    internal_notes = models.TextField(
        blank=True
    )


    # Email notification tracking

    email_sent = models.BooleanField(
        default=False
    )

    email_sent_at = models.DateTimeField(
        null=True,
        blank=True,
    )


    # Timestamps

    follow_up_date = models.DateField(
        null=True,
        blank=True,
        db_index=True,
        help_text="The next scheduled customer follow-up date.",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )


    class Meta:

        ordering = ["-created_at"]

        verbose_name = "Enquiry"

        verbose_name_plural = "Enquiries"


    def __str__(self):

        return f"{self.reference} - {self.full_name}"


# ==================================================
# ENQUIRY PHOTO MODEL
# ==================================================

class EnquiryPhoto(models.Model):

    enquiry = models.ForeignKey(
        Enquiry,
        on_delete=models.CASCADE,
        related_name="photos",
    )

    image = models.ImageField(
        storage=PrivateMediaStorage(),
        upload_to=enquiry_photo_path,
        max_length=255,
    )

    original_filename = models.CharField(
        max_length=255
    )

    original_size = models.PositiveBigIntegerField()

    file_size = models.PositiveBigIntegerField()

    width = models.PositiveIntegerField()

    height = models.PositiveIntegerField()

    uploaded_at = models.DateTimeField(
        auto_now_add=True
    )


    class Meta:

        ordering = ["uploaded_at"]

        verbose_name = "Enquiry photo"

        verbose_name_plural = "Enquiry photos"


    @property
    def storage_saved(self):

        if not self.original_size:

            return 0

        return round(

            (
                1 - self.file_size / self.original_size
            ) * 100,

            2,

        )


    def __str__(self):

        return self.original_filename


# ==================================================
# ENQUIRY ACTIVITY HISTORY
# ==================================================

class EnquiryActivity(models.Model):

    class Action(models.TextChoices):

        STATUS_CHANGED = (
            "status_changed",
            "Status changed"
        )

        QUOTE_UPDATED = (
            "quote_updated",
            "Quotation updated"
        )

        NOTES_UPDATED = (
            "notes_updated",
            "Internal notes updated"
        )

        NOTE_ADDED = (
            "note_added",
            "Activity note added"
        )
        FOLLOW_UP_UPDATED = (
            "follow_up_updated",
            "Follow-up updated",
        )


    enquiry = models.ForeignKey(
        Enquiry,
        on_delete=models.CASCADE,
        related_name="activities",
    )

    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="enquiry_activities",
    )

    action = models.CharField(
        max_length=30,
        choices=Action.choices,
    )

    description = models.TextField()

    previous_value = models.TextField(
        blank=True
    )

    new_value = models.TextField(
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True,
    )


    class Meta:

        ordering = [
            "-created_at",
            "-pk",
        ]

        verbose_name = "Enquiry activity"

        verbose_name_plural = "Enquiry activities"


    def __str__(self):

        return (
            f"{self.enquiry.reference} - "
            f"{self.get_action_display()}"
        )