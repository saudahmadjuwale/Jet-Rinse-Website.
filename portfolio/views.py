import re

from pathlib import Path

from django.http import (
    FileResponse,
    Http404,
    HttpResponse,
    StreamingHttpResponse,
)

from django.shortcuts import (
    get_object_or_404,
    render,
)

from django.views.decorators.http import require_safe

from core.services import SERVICES

from .models import (
    PortfolioPost,
    PortfolioMedia,
)

from .services import get_published_posts


@require_safe
def work_list(request):

    valid_categories = {

        service["slug"]

        for service in SERVICES

    }

    selected_category = request.GET.get(
        "service", ""
    )

    if selected_category not in valid_categories:

        selected_category = ""

    posts = get_published_posts(
        category=selected_category or None
    )

    response = render(
        request,
        "website/our_work.html",
        {

            "work_posts": posts,

            "categories": SERVICES,

            "selected_category": selected_category,

        },
    )

    response["Cache-Control"] = "no-store"

    return response


@require_safe
def work_detail(request, pk):

    post = get_object_or_404(

        PortfolioPost.objects.prefetch_related(
            "media"
        ),

        pk=pk,

        status=PortfolioPost.Status.PUBLISHED,

        permission_confirmed=True,

    )

    slides = post.gallery_slides

    if not slides:

        raise Http404("Project not found.")

    response = render(
        request,
        "website/work_detail.html",
        {

            "post": post,

            "slides": slides,

        },
    )

    response["Cache-Control"] = "no-store"

    return response


def apply_media_headers(response):

    response["Cache-Control"] = (
        "private, no-store"
    )

    response["X-Content-Type-Options"] = (
        "nosniff"
    )

    response["X-Robots-Tag"] = "noindex"

    return response


def video_chunks(
    storage,
    filename,
    start,
    length,
):

    with storage.open(
        filename, "rb"
    ) as file:

        file.seek(start)

        remaining = length

        while remaining > 0:

            chunk = file.read(
                min(remaining, 64 * 1024)
            )

            if not chunk:
                break

            remaining -= len(chunk)

            yield chunk


def invalid_range(size):

    response = HttpResponse(
        status=416
    )

    response["Content-Range"] = (
        f"bytes */{size}"
    )

    response["Accept-Ranges"] = "bytes"

    return apply_media_headers(response)


@require_safe
def serve_media(request, pk):

    media = get_object_or_404(

        PortfolioMedia.objects.select_related(
            "post"
        ),

        pk=pk,

    )

    user = request.user

    is_owner = (

        user.is_authenticated

        and user.is_active

        and user.is_superuser

    )

    is_public = (

        media.post.status
        == PortfolioPost.Status.PUBLISHED

        and media.post.permission_confirmed

    )

    if not is_public and not is_owner:

        raise Http404("Media not found.")

    extension = Path(
        media.file.name
    ).suffix.lower()

    content_types = {

        ".webp": "image/webp",

        ".mp4": "video/mp4",

        ".webm": "video/webm",

    }

    content_type = content_types.get(
        extension
    )

    if not content_type:

        raise Http404("Unsupported media.")

    storage = media.file.storage

    filename = media.file.name

    try:

        size = storage.size(filename)

    except (FileNotFoundError, OSError):

        raise Http404("Media not found.")

    is_video = media.media_type == "video"

    range_header = request.headers.get(
        "Range"
    )

    # Support browser requests for part of a video.

    if (
        is_video
        and range_header
        and request.method == "GET"
    ):

        match = re.fullmatch(
            r"bytes=(\d*)-(\d*)",
            range_header.strip(),
        )

        if not match or size <= 0:

            return invalid_range(size)

        first, last = match.groups()

        try:

            if first:

                start = int(first)

                end = (
                    int(last)
                    if last
                    else size - 1
                )

                end = min(
                    end, size - 1
                )

            elif last:

                suffix_length = int(last)

                if suffix_length <= 0:

                    return invalid_range(size)

                start = max(
                    0, size - suffix_length
                )

                end = size - 1

            else:

                return invalid_range(size)

        except ValueError:

            return invalid_range(size)

        if (
            start >= size
            or end < start
        ):

            return invalid_range(size)

        length = end - start + 1

        response = StreamingHttpResponse(

            video_chunks(
                storage,
                filename,
                start,
                length,
            ),

            status=206,

            content_type=content_type,

        )

        response["Content-Range"] = (
            f"bytes {start}-{end}/{size}"
        )

        response["Content-Length"] = str(length)

        response["Accept-Ranges"] = "bytes"

        return apply_media_headers(response)

    # HEAD requests return metadata only.

    if request.method == "HEAD":

        response = HttpResponse(
            content_type=content_type
        )

        response["Content-Length"] = str(size)

    else:

        try:

            file = storage.open(
                filename, "rb"
            )

        except (FileNotFoundError, OSError):

            raise Http404("Media not found.")

        response = FileResponse(

            file,

            content_type=content_type,

            filename=(
                f"project-media-{media.pk}{extension}"
            ),

            as_attachment=False,

        )

    if is_video:

        response["Accept-Ranges"] = "bytes"

    return apply_media_headers(response)