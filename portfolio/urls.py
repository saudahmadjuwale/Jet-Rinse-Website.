from django.urls import path

from . import views


app_name = "portfolio"


urlpatterns = [

    path(
        "",
        views.work_list,
        name="work_list",
    ),

    path(
        "project/<int:pk>/",
        views.work_detail,
        name="work_detail",
    ),

    path(
        "media/<int:pk>/",
        views.serve_media,
        name="serve_media",
    ),

]