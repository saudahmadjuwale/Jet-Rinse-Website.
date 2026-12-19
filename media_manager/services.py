from pathlib import Path

from django.db.models import Sum

from enquiries.models import EnquiryPhoto
from portfolio.models import PortfolioMedia


# ==================================================
# STORAGE FORMATTING
# ==================================================

def format_bytes(size):

    size = float(size or 0)

    for unit in ["B", "KB", "MB", "GB", "TB"]:

        if size < 1024 or unit == "TB":

            if unit == "B":
                return f"{size:.0f} {unit}"

            return f"{size:.2f} {unit}"

        size /= 1024


def sum_file_sizes(queryset):

    return (
        queryset.aggregate(
            total=Sum("file_size")
        )["total"]
        or 0
    )


# ==================================================
# STORAGE STATISTICS
# ==================================================

def get_storage_summary():

    portfolio_photos = (
        PortfolioMedia.objects.filter(
            media_type="image"
        )
    )

    portfolio_videos = (
        PortfolioMedia.objects.filter(
            media_type="video"
        )
    )

    enquiry_photos = EnquiryPhoto.objects.all()

    photo_bytes = sum_file_sizes(
        portfolio_photos
    )

    video_bytes = sum_file_sizes(
        portfolio_videos
    )

    enquiry_bytes = sum_file_sizes(
        enquiry_photos
    )

    original_enquiry_bytes = (

        enquiry_photos.aggregate(
            total=Sum("original_size")
        )["total"]

        or 0

    )

    total_bytes = (
        photo_bytes
        + video_bytes
        + enquiry_bytes
    )

    photo_count = portfolio_photos.count()

    video_count = portfolio_videos.count()

    enquiry_count = enquiry_photos.count()

    saved_bytes = max(
        0,
        original_enquiry_bytes - enquiry_bytes,
    )

    def percentage(value):

        if not total_bytes:
            return 0

        return round(
            value / total_bytes * 100,
            2,
        )

    return {

        "total_bytes": total_bytes,

        "total_size": format_bytes(total_bytes),

        "total_files": (
            photo_count
            + video_count
            + enquiry_count
        ),

        "photo_count": photo_count,

        "video_count": video_count,

        "enquiry_count": enquiry_count,

        "photo_bytes": photo_bytes,

        "video_bytes": video_bytes,

        "enquiry_bytes": enquiry_bytes,

        "photo_size": format_bytes(photo_bytes),

        "video_size": format_bytes(video_bytes),

        "enquiry_size": format_bytes(enquiry_bytes),

        "photo_percentage": percentage(photo_bytes),

        "video_percentage": percentage(video_bytes),

        "enquiry_percentage": percentage(enquiry_bytes),

        "saved_bytes": saved_bytes,

        "saved_size": format_bytes(saved_bytes),

    }


# ==================================================
# MEDIA LIBRARY RECORDS
# ==================================================

def get_media_records():

    records = []

    portfolio_files = (

        PortfolioMedia.objects

        .select_related("post")

        .order_by("-uploaded_at")

    )

    for item in portfolio_files:

        role = item.effective_role

        role_labels = {

            "before": "Before photograph",

            "after": "After photograph",

            "photo": "Additional photograph",

            "video": "Project video",

        }

        is_public = (

            item.post.status == "published"

            and item.post.permission_confirmed

        )

        records.append({

            "id": item.pk,

            "source": "portfolio",

            "filename": item.original_filename,

            "title": item.post.title,

            "role": role,

            "role_label": role_labels.get(
                role, "Project media"
            ),

            "media_type": item.media_type,

            "file_size": item.file_size,

            "size_label": format_bytes(
                item.file_size
            ),

            "uploaded_at": item.uploaded_at,

            "status": (
                "published" if is_public
                else "draft"
            ),

            "status_label": (
                "Published" if is_public
                else "Private draft"
            ),

            "parent_id": item.post_id,

            "reference": "",

        })


    enquiry_files = (

        EnquiryPhoto.objects

        .select_related("enquiry")

        .order_by("-uploaded_at")

    )

    for item in enquiry_files:

        records.append({

            "id": item.pk,

            "source": "enquiry",

            "filename": item.original_filename,

            "title": item.enquiry.reference,

            "role": "enquiry",

            "role_label": "Enquiry attachment",

            "media_type": "image",

            "file_size": item.file_size,

            "size_label": format_bytes(
                item.file_size
            ),

            "uploaded_at": item.uploaded_at,

            "status": "private",

            "status_label": "Private enquiry",

            "parent_id": item.enquiry_id,

            "reference": item.enquiry.reference,

            "width": item.width,

            "height": item.height,

            "storage_saved": item.storage_saved,

        })

    return records


# ==================================================
# FILTERING AND SORTING
# ==================================================

def filter_media_records(
    records,
    search="",
    media_type="",
    role="",
    status="",
    sort="newest",
):

    search = search.strip().casefold()

    if search:

        records = [

            item for item in records

            if search in " ".join([

                item["filename"],

                item["title"],

                item["reference"],

            ]).casefold()

        ]

    if media_type == "image":

        records = [

            item for item in records

            if item["media_type"] == "image"

        ]

    elif media_type == "video":

        records = [

            item for item in records

            if item["media_type"] == "video"

        ]

    elif media_type == "private":

        records = [

            item for item in records

            if item["source"] == "enquiry"

        ]

    if role in {
        "before", "after", "photo",
        "video", "enquiry",
    }:

        records = [

            item for item in records

            if item["role"] == role

        ]

    if status in {
        "published", "draft", "private",
    }:

        records = [

            item for item in records

            if item["status"] == status

        ]

    if sort == "oldest":

        records.sort(
            key=lambda item: item["uploaded_at"]
        )

    elif sort == "largest":

        records.sort(
            key=lambda item: item["file_size"],
            reverse=True,
        )

    elif sort == "smallest":

        records.sort(
            key=lambda item: item["file_size"]
        )

    elif sort == "filename":

        records.sort(
            key=lambda item: (
                item["filename"].casefold()
            )
        )

    else:

        records.sort(
            key=lambda item: item["uploaded_at"],
            reverse=True,
        )

    return records


# ==================================================
# LOCAL STORAGE CONFIGURATION
# ==================================================

def get_storage_sources():

    return [

        {

            "label": "Portfolio",

            "model": PortfolioMedia,

            "field": "file",

            "prefix": "posts",

        },

        {

            "label": "Customer enquiries",

            "model": EnquiryPhoto,

            "field": "image",

            "prefix": "enquiries",

        },

    ]


# ==================================================
# STORAGE HEALTH INSPECTION
# ==================================================

def inspect_storage():

    missing = []

    orphaned = []

    mismatched = []

    errors = []

    physical_bytes = 0

    physical_count = 0

    referenced_paths = set()

    scanned_paths = set()

    sources = get_storage_sources()

    # Collect database references first.

    for source in sources:

        model = source["model"]

        field_name = source["field"]

        for item in model.objects.all().iterator():

            field = getattr(
                item, field_name
            )

            if not field.name:

                missing.append({

                    "source": source["label"],

                    "id": item.pk,

                    "filename": (
                        item.original_filename
                    ),

                })

                continue

            try:

                path = Path(
                    field.storage.path(
                        field.name
                    )
                ).resolve()

                referenced_paths.add(path)

                if not path.is_file():

                    missing.append({

                        "source": source["label"],

                        "id": item.pk,

                        "filename": (
                            item.original_filename
                        ),

                    })

                    continue

                actual_size = path.stat().st_size

                if actual_size != item.file_size:

                    mismatched.append({

                        "source": source["label"],

                        "id": item.pk,

                        "filename": (
                            item.original_filename
                        ),

                        "recorded_size": format_bytes(
                            item.file_size
                        ),

                        "actual_size": format_bytes(
                            actual_size
                        ),

                    })

            except (
                OSError,
                ValueError,
                NotImplementedError,
            ):

                errors.append(

                    f"Unable to inspect "

                    f"{source['label']} "

                    f"record {item.pk}."

                )


    # Inspect only the known upload directories.

    for source in sources:

        storage = (

            source["model"]

            ._meta.get_field(source["field"])

            .storage

        )

        try:

            root = Path(
                storage.path(
                    source["prefix"]
                )
            )

            if root.is_symlink():

                errors.append(

                    f"Skipped symbolic link in "

                    f"{source['label']} storage."

                )

                continue

            root = root.resolve()

            if not root.exists():
                continue

            for path in root.rglob("*"):

                if path.is_symlink():
                    continue

                if not path.is_file():
                    continue

                resolved = path.resolve()

                if not resolved.is_relative_to(root):
                    continue

                if resolved in scanned_paths:
                    continue

                scanned_paths.add(resolved)

                size = resolved.stat().st_size

                physical_bytes += size

                physical_count += 1

                if resolved not in referenced_paths:

                    orphaned.append({

                        "source": source["label"],

                        "filename": path.relative_to(
                            root
                        ).as_posix(),

                        "size": size,

                        "size_label": format_bytes(
                            size
                        ),

                    })

        except (
            OSError,
            ValueError,
            NotImplementedError,
        ):

            errors.append(

                f"Unable to scan "

                f"{source['label']} storage."

            )


    orphaned_bytes = sum(

        item["size"]

        for item in orphaned

    )

    return {

        "missing": missing,

        "orphaned": orphaned,

        "mismatched": mismatched,

        "errors": errors,

        "missing_count": len(missing),

        "orphaned_count": len(orphaned),

        "mismatched_count": len(mismatched),

        "orphaned_bytes": orphaned_bytes,

        "orphaned_size": format_bytes(
            orphaned_bytes
        ),

        "physical_count": physical_count,

        "physical_bytes": physical_bytes,

        "physical_size": format_bytes(
            physical_bytes
        ),

    }