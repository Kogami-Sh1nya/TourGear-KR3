from django.urls import include, path
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("homepage.urls")),
    path("equipment/", include("equipment.urls")),
    path("loans/", include("loans.urls")),
    path("tourists/", include("tourists.urls")),
]
handler404 = "homepage.views.not_found"


if settings.ENABLE_TOOLBAR:
    import debug_toolbar

    urlpatterns += [path("__debug__/", include(debug_toolbar.urls))]

admin.site.site_header = "TourGear — учет снаряжения"
admin.site.site_title = "TourGear Admin"
admin.site.index_title = "Управление туристическим клубом"

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL, document_root=settings.MEDIA_ROOT
    )
