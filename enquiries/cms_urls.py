from django.urls import path

from . import cms_views


app_name = "cms_enquiries"


urlpatterns = [

    path(
        "",
        cms_views.enquiry_list,
        name="list",
    ),

    path(
        "<int:pk>/",
        cms_views.enquiry_detail,
        name="detail",
    ),

    path(
        "<int:pk>/update/",
        cms_views.enquiry_update,
        name="update",
    ),

    path(
        "<int:pk>/add-note/",
        cms_views.enquiry_add_note,
        name="add_note",
    ),

    path(
        "<int:pk>/delete/",
        cms_views.enquiry_delete,
        name="delete",
    ),

]