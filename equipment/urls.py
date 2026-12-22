from django.urls import path
from . import views

app_name = "equipment"
urlpatterns = [
    path("create/", views.create, name="create"),
    path("<int:pk>/edit/", views.edit, name="edit"),
    path("item/<slug:slug>/", views.detail_slug, name="detail_slug"),
    path("", views.list_view, name="list"),
    path("available/", views.available_view, name="available"),
    path("<int:pk>/", views.detail, name="detail"),
]
