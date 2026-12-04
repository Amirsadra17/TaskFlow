from rest_framework.routers import DefaultRouter
from .api import UserViewSet, TaskViewSet, NotificationViewSet

router = DefaultRouter()
router.register("users", UserViewSet, basename="user")
router.register("tasks", TaskViewSet, basename="task")
router.register("notifications", NotificationViewSet, basename="notification")
urlpatterns = router.urls
