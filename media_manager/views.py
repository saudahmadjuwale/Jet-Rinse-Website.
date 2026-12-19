from django.core.paginator import Paginator

from django.http import (
    FileResponse,
    Http404,
)

from django.shortcuts import (
    get_object_or_404,
    render,
)

from django.views.decorators.cache import never_cache

from django.views.decorators.http import require_safe

from accounts.decorators import owner_required

from enquiries.models import EnquiryPhoto

from .services import (
    get_storage_summary,
    get_media_records,
    filter_media_records,
    inspect_storage,
)


# ==================================================
# MEDIA LIBRARY
# ==================================================

@never_cache
@owner_required
@require_safe
def media_library(request):

    search = request.GET.get(
        "q", ""
    ).strip()[:150]

    media_type = request.GET.get(
        "type", ""
    )

    role = request.GET.get(
        "role", ""
    )

    status = request.GET.get(
        "status", ""
    )

    sort = request.GET.get(
        "sort", "newest"
    )

    if media_type not in {
        "", "image", "video", "private",
    }:
        media_type = ""

    if role not in {
        "", "before", "after",
        "photo", "video", "enquiry",
    }:
        role = ""

    if status not in {
        "", "published", "draft", "private",
    }:
        status = ""

    if sort not in {
        "newest", "oldest", "largest",
        "smallest", "filename",
    }:
        sort = "newest"


    summary = get_storage_summary()

    records = get_media_records()

    records = filter_media_records(

        records,

        search=search,

        media_type=media_type,

        role=role,

        status=status,

        sort=sort,

    )

    paginator = Paginator(
        records, 24
    )

    page_obj = paginator.get_page(
        request.GET.get("page")
    )

    query_params = request.GET.copy()

    query_params.pop(
        "page", None
    )

    response = render(

        request,

        "media_manager/index.html",

        {

            "summary": summary,

            "page_obj": page_obj,

            "result_count": len(records),

            "search": search,

            "selected_type": media_type,

            "selected_role": role,

            "selected_status": status,

            "selected_sort": sort,

            "query_string": query_params.urlencode(),

        },

    )

    response["X-Robots-Tag"] = (
        "noindex, nofollow"
    )

    return response


# ==================================================
# STORAGE HEALTH
# ==================================================

@never_cache
@owner_required
@require_safe
def storage_health(request):

    report = inspect_storage()

    response = render(

        request,

        "media_manager/storage_health.html",

        {

            "summary": get_storage_summary(),

            "report": report,

        },

    )

    response["X-Robots-Tag"] = (
        "noindex, nofollow"
    )

    return response


# ==================================================
# PRIVATE CUSTOMER PHOTOGRAPHS
# ==================================================

@never_cache
@owner_required
@require_safe
def enquiry_photo_preview(request, pk):

    photo = get_object_or_404(
        EnquiryPhoto,
        pk=pk,
    )

    filename = photo.image.name.lower()

    content_types = {

        ".jpg": "image/jpeg",

        ".jpeg": "image/jpeg",

        ".png": "image/png",

        ".webp": "image/webp",

    }

    extension = next(

        (
            ext for ext in content_types

            if filename.endswith(ext)
        ),

        None,

    )

    if not extension:

        raise Http404(
            "Unsupported photograph format."
        )

    try:

        file = photo.image.open("rb")

    except (
        FileNotFoundError,
        OSError,
        ValueError,
    ):

        raise Http404(
            "Photograph not found."
        )

    response = FileResponse(

        file,

        content_type=content_types[extension],

        as_attachment=False,

        filename=(
            f"enquiry-photo-{photo.pk}{extension}"
        ),

    )

    response["Cache-Control"] = (
        "private, no-store"
    )

    response["X-Content-Type-Options"] = (
        "nosniff"
    )

    response["X-Robots-Tag"] = (
        "noindex, nofollow, noarchive"
    )

    return response