from django.urls import path
from . import views

urlpatterns = [
    path("notifications/count/", views.notification_count, name="notification-count"),
    path("notifications/", views.notification_list, name="notification-list"),
    path("notifications/read/", views.mark_all_read, name="notification-read"),
]