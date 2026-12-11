from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path


urlpatterns = [

    path("admin/", admin.site.urls),

    path(
        "our-work/",
        include("portfolio.urls"),
    ),

    path("", include("core.urls")),
    path(
        "enquiries/",
        include("enquiries.urls")
    ),

]


if settings.DEBUG:

    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )