from django.shortcuts import render

from django.utils import timezone

from django.views.decorators.cache import never_cache

from django.views.decorators.http import require_safe

from accounts.decorators import owner_required

from portfolio.models import PortfolioPost

from enquiries.models import Enquiry

from media_manager.services import get_storage_summary


@never_cache
@owner_required
@require_safe
def dashboard_index(request):

    today = timezone.localdate()

    storage = get_storage_summary()


    # Portfolio statistics

    published_posts = (

        PortfolioPost.objects.filter(
            status="published"
        ).count()

    )

    draft_posts = (

        PortfolioPost.objects.filter(
            status="draft"
        ).count()

    )

    recent_posts = (

        PortfolioPost.objects

        .prefetch_related("media")

        .order_by("-updated_at")[:5]

    )


    # Enquiry statistics

    enquiries = Enquiry.objects.all()

    total_enquiries = enquiries.count()

    new_enquiries = enquiries.filter(

        status=Enquiry.Status.NEW

    ).count()

    quoted_enquiries = enquiries.filter(

        status=Enquiry.Status.QUOTED

    ).count()

    booked_enquiries = enquiries.filter(

        status=Enquiry.Status.BOOKED

    ).count()

    completed_enquiries = enquiries.filter(

        status=Enquiry.Status.COMPLETED

    ).count()


    # Follow-up management

    active_enquiries = enquiries.exclude(

        status__in=[

            Enquiry.Status.CLOSED,

            Enquiry.Status.COMPLETED,

        ]

    )

    # ==================================================
    # CUSTOMER FOLLOW-UP MANAGEMENT
    # ==================================================

    today = timezone.localdate()

    active_enquiries = Enquiry.objects.exclude(

        status__in=[

            Enquiry.Status.COMPLETED,

            Enquiry.Status.CLOSED,

        ]

    )

    # Follow-ups that should already have happened.

    overdue_enquiries = active_enquiries.filter(

        follow_up_date__lt=today,

    ).count()


    # Follow-ups scheduled for today.

    today_follow_ups = active_enquiries.filter(

        follow_up_date=today,

    ).count()


    # Next scheduled follow-ups.
    # Overdue enquiries appear first.

    upcoming_follow_ups = active_enquiries.filter(

        follow_up_date__isnull=False,

    ).order_by(

        "follow_up_date",

        "-created_at",

    )[:5]

    recent_enquiries = (

        enquiries

        .order_by("-created_at")[:5]

    )


    response = render(

        request,

        "dashboard/index.html",

        {

            "published_posts": published_posts,

            "draft_posts": draft_posts,

            "recent_posts": recent_posts,

            "media_bytes": storage["total_bytes"],

            "media_size": storage["total_size"],

            "media_count": storage["total_files"],

            "portfolio_photo_count": storage["photo_count"],

            "portfolio_video_count": storage["video_count"],

            "private_attachment_count": storage["enquiry_count"],

            "total_enquiries": total_enquiries,

            "new_enquiries": new_enquiries,

            "quoted_enquiries": quoted_enquiries,

            "booked_enquiries": booked_enquiries,

            "completed_enquiries": completed_enquiries,

            "overdue_enquiries": overdue_enquiries,

            "today_follow_ups": today_follow_ups,

            "upcoming_follow_ups": upcoming_follow_ups,

            "recent_enquiries": recent_enquiries,

            "today": today,

        },

    )

    response["X-Robots-Tag"] = "noindex, nofollow"

    return response