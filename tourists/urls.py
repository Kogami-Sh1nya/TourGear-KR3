from django.urls import path
from . import views

app_name = "tourists"
urlpatterns = [
    path("", views.list_view, name="list"),
    path("create/", views.create, name="create"),
    path("<int:pk>/edit/", views.edit, name="edit"),
]
