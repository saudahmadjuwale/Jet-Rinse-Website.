
import logging

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.shortcuts import redirect
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import EnquiryForm
from .models import Enquiry
from .security import is_submission_allowed

from .services import (
    prepare_enquiry_photos,
    create_enquiry_with_photos,
)

from .notifications import send_enquiry_notification


logger = logging.getLogger(__name__)


# ==================================================
# RENDER FORM ERRORS
# ==================================================

def render_enquiry_errors(
    request,
    form,
    status=400
):

    from core.views import render_home

    response = render_home(
        request,
        quote_form=form
    )

    response.status_code = status

    response["Cache-Control"] = "no-store"

    return response


# ==================================================
# SUCCESS REDIRECT
# ==================================================

def redirect_to_confirmation(request, enquiry):

    request.session["last_enquiry_reference"] = (
        enquiry.reference
    )

    return redirect(
        reverse("core:quote_success")
    )


# ==================================================
# SUBMIT CUSTOMER ENQUIRY
# ==================================================

@require_POST
def submit_enquiry(request):

    form = EnquiryForm(
        request.POST,
        request.FILES
    )


    # 01. CHECK SUBMISSION RATE

    if not is_submission_allowed(request):

        form.add_error(
            None,
            "Too many submission attempts. "
            "Please try again in 15 minutes "
            "or contact us directly."
        )

        response = render_enquiry_errors(
            request,
            form,
            status=429
        )

        response["Retry-After"] = "900"

        return response


    # 02. VALIDATE COMPLETE FORM

    if not form.is_valid():

        return render_enquiry_errors(
            request,
            form
        )


    # 03. CHECK SUBMISSION TOKEN

    submission_id = form.cleaned_data[
        "submission_token"
    ]

    existing_enquiry = Enquiry.objects.filter(
        submission_id=submission_id
    ).first()

    if existing_enquiry:

        return redirect_to_confirmation(
            request,
            existing_enquiry
        )


    # 04. VALIDATE AND PROCESS PHOTOGRAPHS

    try:

        processed_photos = prepare_enquiry_photos(
            form.cleaned_data["photos"]
        )

    except ValidationError as error:

        form.add_error(
            "photos",
            error
        )

        return render_enquiry_errors(
            request,
            form
        )


    # 05. PREPARE ENQUIRY DATABASE RECORD

    enquiry = form.save(
        commit=False
    )

    enquiry.submission_id = submission_id

    enquiry.privacy_acknowledged_at = (
        timezone.now()
    )


    # 06. SAVE ENQUIRY AND PRIVATE PHOTOS

    try:

        enquiry = create_enquiry_with_photos(
            enquiry,
            processed_photos
        )

    except IntegrityError:

        # Another request may already have saved
        # the same unique submission token.

        existing_enquiry = Enquiry.objects.filter(
            submission_id=submission_id
        ).first()

        if existing_enquiry:

            return redirect_to_confirmation(
                request,
                existing_enquiry
            )

        logger.exception(
            "Enquiry database integrity error."
        )

        form.add_error(
            None,
            "We couldn't save your enquiry. "
            "Please try again or contact us directly."
        )

        return render_enquiry_errors(
            request,
            form,
            status=503
        )

    except Exception:

        logger.exception(
            "Failed to save customer enquiry."
        )

        form.add_error(
            None,
            "We couldn't save your enquiry right now. "
            "Please try again or contact us directly."
        )

        return render_enquiry_errors(
            request,
            form,
            status=503
        )


    # 07. NOTIFY THE OWNER
    # Email failure must not remove the enquiry.

    send_enquiry_notification(enquiry)


    # 08. REDIRECT CUSTOMER TO CONFIRMATION

    return redirect_to_confirmation(
        request,
        enquiry
    )
