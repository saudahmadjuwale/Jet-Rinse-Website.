import shutil

from pathlib import Path

from django.conf import settings


# ==================================================
# ACTUAL FILESYSTEM CAPACITY
# ==================================================

def get_disk_capacity():

    path = Path(settings.PRIVATE_MEDIA_ROOT)

    path.mkdir(
        parents=True,
        exist_ok=True
    )

    usage = shutil.disk_usage(path)

    return {

        "total": usage.total,

        "used": usage.used,

        "free": usage.free,

        "used_percentage": round(
            usage.used / usage.total * 100,
            2
        ),

    }


# ==================================================
# ACTUAL DIRECTORY STORAGE
# ==================================================

def get_directory_size(directory):

    directory = Path(directory)

    if not directory.exists():

        return 0

    total_size = 0

    for file in directory.rglob("*"):

        try:

            if file.is_file() and not file.is_symlink():

                total_size += file.stat().st_size

        except FileNotFoundError:

            # A file may have been removed
            # while the directory was scanned.

            continue

    return total_size


# ==================================================
# HUMAN-READABLE STORAGE SIZE
# ==================================================

def format_bytes(size):

    units = [
        "B",
        "KiB",
        "MiB",
        "GiB",
        "TiB",
    ]

    size = float(size)

    for unit in units:

        if size < 1024 or unit == units[-1]:

            return f"{size:.2f} {unit}"

        size /= 1024