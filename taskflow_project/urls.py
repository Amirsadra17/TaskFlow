from django.contrib import admin
from django.urls import path, include
from taskflow.api import CurrentProfileView

urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("", include("taskflow.urls")),
    path("api/profile/", CurrentProfileView.as_view()),
    path("api/", include("taskflow.api_urls")),
]
