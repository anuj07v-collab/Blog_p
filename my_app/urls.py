from django.urls import path

from .views import PostListCreateView, CommentListCreateView, health, readiness

urlpatterns = [
    path("posts/", PostListCreateView.as_view()),
    path("posts/<int:id>/comments/", CommentListCreateView.as_view()),
    path("health/", health),
    path("readiness/", readiness),
]
