from django.conf import settings

from django.conf.urls.static import static

from django.contrib import admin

from django.http import HttpResponse

from django.urls import include, path

from django.views.static import serve


def preview_robots(request):

    return HttpResponse(

        "User-agent: *\nDisallow: /\n",

        content_type="text/plain",

    )


urlpatterns = [

    path(

        "admin/",

        admin.site.urls,

    ),

    path(

        "cms/",

        include("accounts.urls"),

    ),

    path(

        "cms/portfolio/",

        include("portfolio.cms_urls"),

    ),

    path(

        "cms/media/",

        include("media_manager.urls"),

    ),

    path(

        "cms/enquiries/",

        include("enquiries.cms_urls"),

    ),

    path(

        "cms/settings/",

        include("business_settings.urls"),

    ),

    path(

        "cms/",

        include("dashboard.urls"),

    ),

    path(

        "our-work/",

        include("portfolio.urls"),

    ),

    path(

        "enquiries/",

        include("enquiries.urls"),

    ),

    path(

        "",

        include("core.urls"),

    ),

]


if settings.DEBUG:

    urlpatterns += static(

        settings.MEDIA_URL,

        document_root=settings.MEDIA_ROOT,

    )


elif settings.PREVIEW_MODE:

    urlpatterns += [

        path(

            "media/<path:path>",

            serve,

            {

                "document_root": settings.MEDIA_ROOT,

            },

        ),

    ]


if settings.PREVIEW_MODE:

    urlpatterns.insert(

        0,

        path(

            "robots.txt",

            preview_robots,

        ),

    )