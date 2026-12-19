from django.urls import path

from . import views


app_name = "media_manager"


urlpatterns = [

    path(

        "",

        views.media_library,

        name="library",

    ),

    path(

        "storage-health/",

        views.storage_health,

        name="storage_health",

    ),

    path(

        "enquiry-photo/<int:pk>/",

        views.enquiry_photo_preview,

        name="enquiry_photo",

    ),

]