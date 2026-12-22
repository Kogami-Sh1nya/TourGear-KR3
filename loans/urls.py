from django.urls import path
from . import views

app_name = "loans"
urlpatterns = [
    path("", views.list_view, name="list"),
    path("create/", views.create, name="create"),
    path("<int:pk>/", views.detail, name="detail"),
    path("<int:pk>/edit/", views.edit, name="edit"),
    path("<int:pk>/cancel/", views.cancel, name="cancel"),
    path("<int:pk>/complete/", views.complete, name="complete"),
]
