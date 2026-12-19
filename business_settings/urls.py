from django.urls import path

from . import views


app_name = "business_settings"


urlpatterns = [

    path(
        "",
        views.settings_index,
        name="index",
    ),

    path(
        "password/",
        views.change_password,
        name="password",
    ),

]