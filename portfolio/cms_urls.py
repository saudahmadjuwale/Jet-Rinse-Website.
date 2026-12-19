from django.urls import path

from . import cms_views


app_name = "cms_portfolio"


urlpatterns = [

    path(
        "",
        cms_views.post_list,
        name="list",
    ),

    path(
        "create/",
        cms_views.post_create,
        name="create",
    ),

    path(
        "<int:pk>/edit/",
        cms_views.post_edit,
        name="edit",
    ),

    path(
        "<int:pk>/unpublish/",
        cms_views.post_unpublish,
        name="unpublish",
    ),

    path(
        "<int:pk>/delete/",
        cms_views.post_delete,
        name="delete",
    ),

]