from django.urls import path

from . import views


app_name = "portfolio"


urlpatterns = [
    path("", views.work_list, name="work_list"),
]