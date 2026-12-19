from .models import PortfolioPost


def get_published_posts(
    category=None,
    limit=None,
):

    published = (

        PortfolioPost.objects

        .filter(
            status=PortfolioPost.Status.PUBLISHED,
            permission_confirmed=True,
            media__isnull=False,
        )

        .distinct()

        .prefetch_related("media")

        .order_by(
            "-published_at",
            "-pk",
        )

    )

    if category:

        published = published.filter(
            category=category
        )

    if limit is not None:

        published = published[:limit]

    return [

        {

            "id": post.pk,

            "title": post.title,

            "caption": post.caption,

            "category": post.category,

            "service": post.get_category_display(),

            "cover": post.cover_media,

            "before": post.before_media,

            "after": post.after_media,

            "slides": post.gallery_slides,

            "media_count": len(
                post.media.all()
            ),

            "published_at": post.published_at,

            "is_demo": False,

        }

        for post in published

    ]