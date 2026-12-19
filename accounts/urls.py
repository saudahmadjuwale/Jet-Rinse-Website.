from django.urls import path

from . import views


app_name = "accounts"


urlpatterns = [

    path(
        "login/",
        views.owner_login,
        name="login",
    ),

    path(
        "logout/",
        views.owner_logout,
        name="logout",
    ),

]