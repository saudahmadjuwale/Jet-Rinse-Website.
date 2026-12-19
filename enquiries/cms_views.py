import logging
import re

from django.contrib import messages
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, Q, F
from django.shortcuts import (
    get_object_or_404,
    redirect,
    render,
)
from django.views.decorators.cache import never_cache
from django.views.decorators.http import (
    require_safe,
    require_http_methods,
    require_POST,
)

from accounts.decorators import owner_required

from .models import (
    Enquiry,
    EnquiryActivity,
)

from .cms_forms import (
    EnquiryFilterForm,
    EnquiryManagementForm,
    EnquiryNoteForm,
    EnquiryDeleteForm,
)


logger = logging.getLogger(__name__)


# ==================================================
# RESPONSE PROTECTION
# ==================================================

def protected_response(response):

    response["X-Robots-Tag"] = (
        "noindex, nofollow, noarchive"
    )

    response["Cache-Control"] = (
        "private, no-store"
    )

    return response


# ==================================================
# CUSTOMER CONTACT LINKS
# ==================================================

def get_contact_links(enquiry):

    raw_phone = enquiry.phone.strip()

    phone = re.sub(
        r"[^\d+]",
        "",
        raw_phone,
    )

    if not re.fullmatch(
        r"\+?[0-9]{7,15}",
        phone,
    ):

        phone = ""

    whatsapp_number = ""

    if phone.startswith("+"):

        whatsapp_number = phone[1:]

    elif phone.startswith("00"):

        whatsapp_number = phone[2:]

    elif re.fullmatch(r"0[1-9][0-9]{9}", phone):

        whatsapp_number = "44" + phone[1:]

    if not re.fullmatch(
        r"[1-9][0-9]{7,14}",
        whatsapp_number,
    ):

        whatsapp_number = ""

    return {

        "telephone": (
            f"tel:{phone}"
            if phone
            else ""
        ),

        "whatsapp": (
            f"https://wa.me/{whatsapp_number}"
            if whatsapp_number
            else ""
        ),

    }


# ==================================================
# ACTIVITY LOGGING
# ==================================================

def create_activity(
    enquiry,
    user,
    action,
    description,
    previous_value="",
    new_value="",
):

    return EnquiryActivity.objects.create(

        enquiry=enquiry,

        performed_by=user,

        action=action,

        description=description,

        previous_value=previous_value,

        new_value=new_value,

    )


# ==================================================
# FORMAT QUOTATION
# ==================================================

def format_quote(value):

    if value is None:

        return "Not recorded"

    return f"£{value:,.2f}"


# ==================================================
# FORMAT FOLLOW-UP DATE
# ==================================================

def format_follow_up(value):

    if value is None:

        return "Not scheduled"

    return value.strftime("%d %b %Y")


# ==================================================
# ENQUIRIES LIST
# ==================================================

@never_cache
@owner_required
@require_safe
def enquiry_list(request):

    filter_form = EnquiryFilterForm(
        request.GET
    )

    enquiries = Enquiry.objects.annotate(

        photo_count=Count("photos")

    )

    if filter_form.is_valid():

        filters = filter_form.cleaned_data

        search = filters.get(
            "q", ""
        ).strip()

        status = filters.get("status")

        service = filters.get("service")

        date_from = filters.get("date_from")

        date_to = filters.get("date_to")

        sort = filters.get(
            "sort"
        ) or "newest"

        # SEARCH

        if search:

            enquiries = enquiries.filter(

                Q(full_name__icontains=search)

                | Q(reference__icontains=search)

                | Q(phone__icontains=search)

                | Q(email__icontains=search)

                | Q(postcode__icontains=search)

            )

        # STATUS FILTER

        if status:

            enquiries = enquiries.filter(
                status=status
            )

        # SERVICE FILTER

        if service:

            enquiries = enquiries.filter(
                service=service
            )

        # DATE FILTERS

        if date_from:

            enquiries = enquiries.filter(
                created_at__date__gte=date_from
            )

        if date_to:

            enquiries = enquiries.filter(
                created_at__date__lte=date_to
            )

        # SORTING

        sort_options = {

            "newest": [
                "-created_at", "-pk"
            ],

            "oldest": [
                "created_at", "pk"
            ],

            "updated": [
                "-updated_at", "-pk"
            ],

            "quote_high": [

                F("quoted_price").desc(
                    nulls_last=True
                ),

                "-pk",

            ],

            "quote_low": [

                F("quoted_price").asc(
                    nulls_last=True
                ),

                "-pk",

            ],

            "customer": [
                "full_name", "pk"
            ],

        }

        enquiries = enquiries.order_by(
            *sort_options[sort]
        )

    else:

        enquiries = enquiries.none()

    # ==================================================
    # ENQUIRY STATISTICS
    # ==================================================

    statistics = Enquiry.objects.aggregate(

        total=Count("pk"),

        new=Count(
            "pk",
            filter=Q(status="new"),
        ),

        contacted=Count(
            "pk",
            filter=Q(status="contacted"),
        ),

        quoted=Count(
            "pk",
            filter=Q(status="quoted"),
        ),

        booked=Count(
            "pk",
            filter=Q(status="booked"),
        ),

        completed=Count(
            "pk",
            filter=Q(status="completed"),
        ),

        closed=Count(
            "pk",
            filter=Q(status="closed"),
        ),

    )

    # ==================================================
    # PAGINATION
    # ==================================================

    paginator = Paginator(
        enquiries, 20
    )

    page_obj = paginator.get_page(
        request.GET.get("page")
    )

    query_params = request.GET.copy()

    query_params.pop("page", None)

    return protected_response(

        render(

            request,

            "enquiries/cms/list.html",

            {

                "filter_form": filter_form,

                "statistics": statistics,

                "page_obj": page_obj,

                "result_count": paginator.count,

                "query_string": query_params.urlencode(),

            },

        )

    )


# ==================================================
# ENQUIRY DETAILS
# ==================================================

@never_cache
@owner_required
@require_safe
def enquiry_detail(request, pk):

    enquiry = get_object_or_404(

        Enquiry.objects.prefetch_related(
            "photos"
        ),

        pk=pk,

    )

    return render_enquiry_detail(
        request,
        enquiry,
    )


# ==================================================
# RENDER ENQUIRY DETAILS
# ==================================================

def render_enquiry_detail(
    request,
    enquiry,
    management_form=None,
    note_form=None,
    status=200,
):

    if management_form is None:

        management_form = EnquiryManagementForm(

            instance=enquiry,

            initial={

                "expected_updated_at":
                    enquiry.updated_at.isoformat(),

            },

        )

    if note_form is None:

        note_form = EnquiryNoteForm()

    activities = (

        enquiry.activities

        .select_related("performed_by")

        .order_by(
            "-created_at",
            "-pk",
        )

    )

    activity_page = Paginator(

        activities, 25

    ).get_page(

        request.GET.get("activity_page")

    )

    return protected_response(

        render(

            request,

            "enquiries/cms/detail.html",

            {

                "enquiry": enquiry,

                "management_form": management_form,

                "note_form": note_form,

                "photos": enquiry.photos.all(),

                "activity_page": activity_page,

                "contact_links":
                    get_contact_links(enquiry),

            },

            status=status,

        )

    )


# ==================================================
# UPDATE ENQUIRY
# ==================================================

@never_cache
@owner_required
@require_POST
def enquiry_update(request, pk):

    with transaction.atomic():

        enquiry = get_object_or_404(

            Enquiry.objects.select_for_update(),

            pk=pk,

        )

        # ==========================================
        # RECORD PREVIOUS VALUES
        # ==========================================

        previous_status = enquiry.status

        previous_status_label = (
            enquiry.get_status_display()
        )

        previous_quote = enquiry.quoted_price

        previous_notes = enquiry.internal_notes

        previous_follow_up = enquiry.follow_up_date

        previous_updated_at = (
            enquiry.updated_at.isoformat()
        )

        # ==========================================
        # VALIDATE FORM
        # ==========================================

        form = EnquiryManagementForm(

            request.POST,

            instance=enquiry,

        )

        valid = form.is_valid()

        # Prevent older forms from overwriting
        # more recent enquiry changes.

        if valid:

            if (

                form.cleaned_data["expected_updated_at"]

                != previous_updated_at

            ):

                form.add_error(

                    None,

                    "This enquiry was updated after "
                    "you opened it. Reload the page "
                    "before saving again.",

                )

                valid = False

        # ==========================================
        # PROCESS VALID UPDATES
        # ==========================================

        if valid:

            updated = form.save(commit=False)

            changes = []

            # ======================================
            # STATUS CHANGE
            # ======================================

            if updated.status != previous_status:

                changes.append({

                    "action":
                        EnquiryActivity.Action.STATUS_CHANGED,

                    "description":
                        "Enquiry status was updated.",

                    "previous_value":
                        previous_status_label,

                    "new_value":
                        updated.get_status_display(),

                })

            # ======================================
            # QUOTATION CHANGE
            # ======================================

            if updated.quoted_price != previous_quote:

                changes.append({

                    "action":
                        EnquiryActivity.Action.QUOTE_UPDATED,

                    "description":
                        "Quotation amount was updated.",

                    "previous_value":
                        format_quote(previous_quote),

                    "new_value":
                        format_quote(updated.quoted_price),

                })

            # ======================================
            # INTERNAL NOTES CHANGE
            # ======================================

            if updated.internal_notes != previous_notes:

                changes.append({

                    "action":
                        EnquiryActivity.Action.NOTES_UPDATED,

                    "description":
                        "Internal notes were updated.",

                    "previous_value":
                        previous_notes,

                    "new_value":
                        updated.internal_notes,

                })

            # ======================================
            # FOLLOW-UP DATE CHANGE
            # ======================================

            if updated.follow_up_date != previous_follow_up:

                if previous_follow_up is None:

                    description = (
                        "A customer follow-up was scheduled."
                    )

                elif updated.follow_up_date is None:

                    description = (
                        "The scheduled follow-up was removed."
                    )

                else:

                    description = (
                        "The customer follow-up was rescheduled."
                    )

                changes.append({

                    "action":
                        EnquiryActivity.Action.FOLLOW_UP_UPDATED,

                    "description":
                        description,

                    "previous_value":
                        format_follow_up(
                            previous_follow_up
                        ),

                    "new_value":
                        format_follow_up(
                            updated.follow_up_date
                        ),

                })

            # ======================================
            # SAVE ALL CHANGES
            # ======================================

            if changes:

                updated.save(

                    update_fields=[

                        "status",

                        "quoted_price",

                        "follow_up_date",

                        "internal_notes",

                        "updated_at",

                    ]

                )

                # Create a separate activity
                # record for every changed field.

                for change in changes:

                    create_activity(

                        enquiry=updated,

                        user=request.user,

                        **change,

                    )

                messages.success(

                    request,

                    "Enquiry updated successfully.",

                )

            else:

                messages.info(

                    request,

                    "No changes were made.",

                )

            return redirect(

                "cms_enquiries:detail",

                pk=pk,

            )

    # ==============================================
    # INVALID FORM
    # ==============================================

    # ModelForm validation can modify its in-memory
    # model instance. Reload the saved enquiry so
    # the summary displays actual database values.

    enquiry.refresh_from_db()

    return render_enquiry_detail(

        request,

        enquiry,

        management_form=form,

        status=400,

    )


# ==================================================
# ADD ACTIVITY NOTE
# ==================================================

@never_cache
@owner_required
@require_POST
def enquiry_add_note(request, pk):

    form = EnquiryNoteForm(
        request.POST
    )

    with transaction.atomic():

        enquiry = get_object_or_404(

            Enquiry.objects.select_for_update(),

            pk=pk,

        )

        if form.is_valid():

            create_activity(

                enquiry=enquiry,

                user=request.user,

                action=EnquiryActivity.Action.NOTE_ADDED,

                description=form.cleaned_data["note"],

            )

            enquiry.save(

                update_fields=["updated_at"]

            )

            messages.success(

                request,

                "Activity note added successfully.",

            )

            return redirect(

                "cms_enquiries:detail",

                pk=pk,

            )

    return render_enquiry_detail(

        request,

        enquiry,

        note_form=form,

        status=400,

    )


# ==================================================
# PRIVATE FILE CLEANUP
# ==================================================

def delete_attachment(storage, filename):

    if not filename:

        return

    try:

        storage.delete(filename)

    except Exception:

        logger.exception(

            "Unable to delete an enquiry attachment."

        )


# ==================================================
# PERMANENT ENQUIRY DELETION
# ==================================================

@never_cache
@owner_required
@require_http_methods(["GET", "POST"])
def enquiry_delete(request, pk):

    enquiry = get_object_or_404(

        Enquiry,

        pk=pk,

    )

    form = EnquiryDeleteForm(

        request.POST
        if request.method == "POST"
        else None,

        enquiry=enquiry,

    )

    if request.method == "POST":

        with transaction.atomic():

            enquiry = get_object_or_404(

                Enquiry.objects.select_for_update(),

                pk=pk,

            )

            # Only closed enquiries can be
            # permanently deleted.

            if enquiry.status != Enquiry.Status.CLOSED:

                form.add_error(

                    None,

                    "Close this enquiry before "
                    "permanently deleting it.",

                )

            elif form.is_valid():

                files = [

                    (

                        photo.image.storage,

                        photo.image.name,

                    )

                    for photo in enquiry.photos.all()

                ]

                enquiry.delete()

                # Remove physical files only after
                # the database transaction succeeds.

                for storage, filename in files:

                    transaction.on_commit(

                        lambda s=storage, n=filename:
                            delete_attachment(s, n),

                        robust=True,

                    )

                messages.success(

                    request,

                    "Enquiry deleted successfully.",

                )

                return redirect(

                    "cms_enquiries:list"

                )

    return protected_response(

        render(

            request,

            "enquiries/cms/delete.html",

            {

                "enquiry": enquiry,

                "form": form,

            },

        )

    )