
import logging

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils import timezone


logger = logging.getLogger(__name__)


# ==================================================
# SEND OWNER ENQUIRY NOTIFICATION
# ==================================================

def send_enquiry_notification(enquiry):

    if enquiry.email_sent:
        return True

    try:

        photo_count = enquiry.photos.count()

        subject = (
            f"New Jet & Rinse enquiry - "
            f"{enquiry.reference}"
        )


        # Plain-text email fallback

        text_content = (
            "New Jet & Rinse website enquiry\n\n"
            f"Reference: {enquiry.reference}\n"
            f"Name: {enquiry.full_name}\n"
            f"Phone: {enquiry.phone}\n"
            f"Email: {enquiry.email}\n"
            f"Postcode: {enquiry.postcode}\n"
            f"Service: {enquiry.get_service_display()}\n"
            f"Photographs: {photo_count}\n\n"
            f"Customer message:\n"
            f"{enquiry.message or 'No message provided.'}\n\n"
            "Log in to your management dashboard "
            "to review this enquiry."
        )


        # Branded HTML email

        html_content = render_to_string(
            "emails/new_enquiry.html",
            {
                "enquiry": enquiry,
                "photo_count": photo_count,
            }
        )


        # Create email

        email = EmailMultiAlternatives(

            subject=subject,

            body=text_content,

            from_email=settings.DEFAULT_FROM_EMAIL,

            to=[
                settings.ENQUIRY_NOTIFICATION_EMAIL
            ],

            reply_to=[
                enquiry.email
            ],

        )


        # Attach HTML version

        email.attach_alternative(
            html_content,
            "text/html"
        )


        # Send notification

        sent_count = email.send(
            fail_silently=False
        )

        if sent_count != 1:

            logger.warning(
                "Enquiry notification was not sent: %s",
                enquiry.reference
            )

            return False


        # Record delivery status

        enquiry.email_sent = True

        enquiry.email_sent_at = timezone.now()

        enquiry.save(
            update_fields=[
                "email_sent",
                "email_sent_at",
                "updated_at",
            ]
        )

        return True


    except Exception:

        logger.exception(
            "Enquiry notification failed: %s",
            enquiry.reference
        )

        return False
