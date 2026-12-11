from django.contrib import admin

from enquiries.models import Enquiry, EnquiryPhoto


@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):

    list_display = (
        "reference",
        "full_name",
        "service",
        "status",
        "email_sent",
        "created_at",
    )

    list_filter = (
        "status",
        "service",
        "email_sent",
        "created_at",
    )

    search_fields = (
        "reference",
        "full_name",
        "email",
        "phone",
        "postcode",
    )

    readonly_fields = (
        "reference",
        "email_sent",
        "email_sent_at",
        "created_at",
        "updated_at",
    )

    ordering = ("-created_at",)

    list_per_page = 25

    def has_delete_permission(self, request, obj=None):

        # Enable deletion after implementing
        # physical media cleanup.

        return False