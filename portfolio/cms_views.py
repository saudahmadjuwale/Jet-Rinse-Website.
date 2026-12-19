import logging

from collections import Counter

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Count
from django.shortcuts import (
    get_object_or_404,
    redirect,
    render,
)
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import (
    require_http_methods,
    require_POST,
    require_safe,
)

from accounts.decorators import owner_required

from .forms import PortfolioPostForm

from .models import (
    PortfolioPost,
    PortfolioMedia,
)

from .uploads import (
    MAX_MEDIA_ITEMS,
    MAX_ADDITIONAL_PHOTOS,
    MAX_POST_SIZE,
    prepare_upload,
)


logger = logging.getLogger(__name__)


# ==================================================
# FILE DELETION
# ==================================================

def safe_delete_file(storage, name):

    if not name:
        return

    try:

        storage.delete(name)

    except Exception:

        logger.exception(
            "Unable to delete portfolio file."
        )


def delete_media_after_commit(item):

    storage = item.file.storage

    filename = item.file.name

    item.delete()

    transaction.on_commit(
        lambda: safe_delete_file(
            storage,
            filename,
        ),
        robust=True,
    )


# ==================================================
# PORTFOLIO LIST
# ==================================================

@never_cache
@owner_required
@require_safe
def post_list(request):

    selected_status = request.GET.get(
        "status", ""
    )

    posts = (
        PortfolioPost.objects
        .prefetch_related("media")
        .annotate(media_count=Count("media"))
    )

    if selected_status in {
        "draft", "published"
    }:

        posts = posts.filter(
            status=selected_status
        )

    else:

        selected_status = ""

    return render(
        request,
        "portfolio/list.html",
        {
            "posts": posts,

            "selected_status": selected_status,

            "total_posts": (
                PortfolioPost.objects.count()
            ),

            "published_posts": (
                PortfolioPost.objects.filter(
                    status="published"
                ).count()
            ),

            "draft_posts": (
                PortfolioPost.objects.filter(
                    status="draft"
                ).count()
            ),
        },
    )


# ==================================================
# SINGLE UPLOAD SLOT
# ==================================================

def get_single_upload(request, field_name):

    files = request.FILES.getlist(
        field_name
    )

    if len(files) > 1:

        raise ValidationError(
            "Only one file is allowed in this slot."
        )

    return files[0] if files else None


# ==================================================
# MEDIA VALIDATION AND REPLACEMENT
# ==================================================

def prepare_media_changes(
    request,
    existing_media,
    action,
):

    remove_ids = set(
        request.POST.getlist("remove_media")
    )

    known_ids = {
        str(item.pk)
        for item in existing_media
    }

    if not remove_ids.issubset(known_ids):

        raise ValidationError(
            "Invalid media selection."
        )

    removed = {}

    incoming = []

    for item in existing_media:

        if str(item.pk) in remove_ids:

            removed[item.pk] = item

    # Before, after and video are single slots.

    single_slots = {

        "before": "before_image",

        "after": "after_image",

        "video": "project_video",

    }

    for role, field_name in single_slots.items():

        upload = get_single_upload(
            request,
            field_name,
        )

        if upload:

            for item in existing_media:

                if item.effective_role == role:

                    removed[item.pk] = item

            incoming.append(
                (role, upload)
            )

    # Replace an individual additional photograph.

    for item in existing_media:

        if item.effective_role != "photo":
            continue

        replacement = get_single_upload(
            request,
            f"replace_photo_{item.pk}",
        )

        if replacement:

            removed[item.pk] = item

            incoming.append(
                ("photo", replacement)
            )

    # Add new additional photographs.

    for upload in request.FILES.getlist(
        "additional_photos"
    ):

        incoming.append(
            ("photo", upload)
        )

    retained = [

        item for item in existing_media

        if item.pk not in removed

    ]

    roles = Counter(
        item.effective_role
        for item in retained
    )

    roles.update(
        role for role, upload in incoming
    )

    if roles["before"] > 1:

        raise ValidationError(
            "Only one before photograph is allowed."
        )

    if roles["after"] > 1:

        raise ValidationError(
            "Only one after photograph is allowed."
        )

    if roles["video"] > 1:

        raise ValidationError(
            "Only one project video is allowed."
        )

    if roles["photo"] > MAX_ADDITIONAL_PHOTOS:

        raise ValidationError(
            "A maximum of five additional "
            "photographs is allowed."
        )

    media_count = sum(roles.values())

    if media_count > MAX_MEDIA_ITEMS:

        raise ValidationError(
            "A maximum of eight media files "
            "is allowed per post."
        )

    if action == "publish":

        if not media_count:

            raise ValidationError(
                "Add at least one media file "
                "before publishing."
            )

        if bool(roles["before"]) != bool(
            roles["after"]
        ):

            raise ValidationError(
                "Upload both before and after "
                "photographs to publish a comparison."
            )

    if sum(
        upload.size
        for role, upload in incoming
    ) > MAX_POST_SIZE:

        raise ValidationError(
            "The combined upload exceeds 100 MB."
        )

    prepared = [

        prepare_upload(upload, role)

        for role, upload in incoming

    ]

    total_size = (

        sum(
            item.file_size
            for item in retained
        )

        +

        sum(
            item["file_size"]
            for item in prepared
        )

    )

    if total_size > MAX_POST_SIZE:

        raise ValidationError(
            "Total stored media must not "
            "exceed 100 MB per post."
        )

    return (
        retained,
        list(removed.values()),
        prepared,
    )


# ==================================================
# AUTOMATIC MEDIA ORDER AND COVER
# ==================================================

def arrange_media(post):

    items = list(
        post.media.all()
    )

    priority = {

        "before": 0,

        "after": 1,

        "photo": 2,

        "video": 3,

    }

    items.sort(
        key=lambda item: (
            priority.get(
                item.effective_role, 4
            ),
            item.display_order,
            item.pk,
        )
    )

    cover = next(
        (
            item for item in items
            if item.effective_role == "after"
        ),
        None,
    )

    if cover is None:

        cover = next(
            (
                item for item in items
                if item.effective_role == "photo"
            ),
            items[0] if items else None,
        )

    for index, item in enumerate(items):

        item.media_role = item.effective_role

        item.display_order = index

        item.is_cover = (
            cover is not None
            and item.pk == cover.pk
        )

    PortfolioMedia.objects.bulk_update(
        items,
        [
            "media_role",
            "display_order",
            "is_cover",
        ],
    )


# ==================================================
# CREATE / EDIT POST
# ==================================================

def handle_post_form(request, post=None):

    editing = post is not None

    existing_media = (
        list(post.media.all())
        if editing
        else []
    )

    original_updated_at = (
        post.updated_at
        if editing
        else None
    )

    form = PortfolioPostForm(

        request.POST
        if request.method == "POST"
        else None,

        instance=post,

    )

    if (
        request.method == "POST"
        and form.is_valid()
    ):

        action = request.POST.get(
            "action", "draft"
        )

        saved_files = []

        try:

            if action not in {
                "draft", "publish"
            }:

                raise ValidationError(
                    "Invalid publishing action."
                )

            if (
                action == "publish"
                and not form.cleaned_data[
                    "permission_confirmed"
                ]
            ):

                raise ValidationError(
                    "Confirm publication permission "
                    "before publishing."
                )

            (
                retained,
                removed,
                prepared,
            ) = prepare_media_changes(
                request,
                existing_media,
                action,
            )

            with transaction.atomic():

                if editing:

                    locked_post = (
                        PortfolioPost.objects
                        .select_for_update()
                        .get(pk=post.pk)
                    )

                    if (
                        locked_post.updated_at
                        != original_updated_at
                    ):

                        raise ValidationError(
                            "This project has changed. "
                            "Reload the page before saving."
                        )

                saved_post = form.save(
                    commit=False
                )

                if not editing:

                    saved_post.created_by = (
                        request.user
                    )

                if action == "publish":

                    saved_post.status = (
                        PortfolioPost.Status.PUBLISHED
                    )

                    if not saved_post.published_at:

                        saved_post.published_at = (
                            timezone.now()
                        )

                else:

                    saved_post.status = (
                        PortfolioPost.Status.DRAFT
                    )

                    saved_post.published_at = None

                saved_post.save()

                # Remove old or replaced media.

                for item in removed:

                    delete_media_after_commit(
                        item
                    )

                next_order = max(
                    [
                        item.display_order
                        for item in retained
                    ],
                    default=0,
                ) + 1

                # Save new media files.

                for index, upload in enumerate(
                    prepared
                ):

                    media = PortfolioMedia(

                        post=saved_post,

                        media_type=upload[
                            "media_type"
                        ],

                        media_role=upload[
                            "media_role"
                        ],

                        original_filename=upload[
                            "original_filename"
                        ],

                        file_size=upload[
                            "file_size"
                        ],

                        display_order=(
                            next_order + index
                        ),

                    )

                    media.file.save(

                        upload["filename"],

                        upload["file"],

                        save=False,

                    )

                    saved_files.append(
                        (
                            media.file.storage,
                            media.file.name,
                        )
                    )

                    media.save()

                # Select the cover automatically.

                arrange_media(saved_post)

        except ValidationError as error:

            for storage, filename in saved_files:

                safe_delete_file(
                    storage,
                    filename,
                )

            form.add_error(
                None,
                error,
            )

        except Exception:

            for storage, filename in saved_files:

                safe_delete_file(
                    storage,
                    filename,
                )

            logger.exception(
                "Unable to save portfolio post."
            )

            form.add_error(
                None,
                "The post could not be saved. "
                "Please try again."
            )

        else:

            if action == "publish":

                messages.success(
                    request,
                    "Project published successfully."
                )

            else:

                messages.success(
                    request,
                    "Draft saved successfully."
                )

            return redirect(
                "cms_portfolio:list"
            )

    # Reload existing media after a failed save.

    if editing:

        existing_media = list(
            PortfolioMedia.objects.filter(
                post_id=post.pk
            )
        )

    before_items = [

        item for item in existing_media

        if item.effective_role == "before"

    ]

    after_items = [

        item for item in existing_media

        if item.effective_role == "after"

    ]

    photos = [

        item for item in existing_media

        if item.effective_role == "photo"

    ]

    videos = [

        item for item in existing_media

        if item.effective_role == "video"

    ]

    return render(
        request,
        "portfolio/form.html",
        {

            "form": form,

            "post": post,

            "editing": editing,

            "before_items": before_items,

            "after_items": after_items,

            "photos": photos,

            "videos": videos,

            "photo_count": len(photos),

        },
    )


@never_cache
@owner_required
@require_http_methods(["GET", "POST"])
def post_create(request):

    return handle_post_form(request)


@never_cache
@owner_required
@require_http_methods(["GET", "POST"])
def post_edit(request, pk):

    post = get_object_or_404(
        PortfolioPost,
        pk=pk,
    )

    return handle_post_form(
        request,
        post=post,
    )


# ==================================================
# UNPUBLISH
# ==================================================

@never_cache
@owner_required
@require_POST
def post_unpublish(request, pk):

    post = get_object_or_404(
        PortfolioPost,
        pk=pk,
    )

    post.status = PortfolioPost.Status.DRAFT

    post.published_at = None

    post.save(
        update_fields=[
            "status",
            "published_at",
            "updated_at",
        ]
    )

    messages.success(
        request,
        "Project unpublished and moved to drafts."
    )

    return redirect(
        "cms_portfolio:list"
    )


# ==================================================
# DELETE POST
# ==================================================

@never_cache
@owner_required
@require_http_methods(["GET", "POST"])
def post_delete(request, pk):

    post = get_object_or_404(
        PortfolioPost,
        pk=pk,
    )

    if request.method == "POST":

        with transaction.atomic():

            post = (
                PortfolioPost.objects
                .select_for_update()
                .get(pk=pk)
            )

            files = [

                (
                    item.file.storage,
                    item.file.name,
                )

                for item in post.media.all()

            ]

            post.delete()

            for storage, filename in files:

                transaction.on_commit(

                    lambda s=storage, n=filename:
                        safe_delete_file(s, n),

                    robust=True,

                )

        messages.success(
            request,
            "Project deleted successfully."
        )

        return redirect(
            "cms_portfolio:list"
        )

    return render(
        request,
        "portfolio/delete.html",
        {
            "post": post,
        },
    )