from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import PostViewSet, CommentViewSet, post_stream

router = DefaultRouter()
router.register("posts", PostViewSet, basename="posts")
router.register(
    r"posts/(?P<post_slug>[\w-]+)/comments",
    CommentViewSet,
    basename="comments",
)

urlpatterns = [
    path("", include(router.urls)),
    path("posts/stream/", post_stream, name="post-stream"),
]