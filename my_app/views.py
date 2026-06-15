from django.http import JsonResponse
from django.shortcuts import get_object_or_404

from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated, AllowAny 
from rest_framework.response import Response

from .models import Post, Comment
from .serializers import ( PostSerializer, CommentSerializer )


class PostListCreateView(generics.ListCreateAPIView):

    queryset = Post.objects.all()
    serializer_class = PostSerializer

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsAuthenticated()]
        return [AllowAny()]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    def create(self, request, *args, **kwargs):
        try:
            return super().create(request, *args, **kwargs)

        except Exception as e:
            return Response(
                {
                    "success": False,
                    "message": "Failed to create post",
                    "error": str(e)
                },
                status=status.HTTP_400_BAD_REQUEST
            )


class CommentListCreateView(generics.ListCreateAPIView):

    serializer_class = CommentSerializer

    def get_queryset(self):
        try:
            return Comment.objects.filter(
                post_id=self.kwargs["id"]
            )

        except Exception:
            return Comment.objects.none()

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsAuthenticated()]
        return [AllowAny()]

    def perform_create(self, serializer):

        post = get_object_or_404(
            Post, id=self.kwargs["id"]
        )

        serializer.save(
            author=self.request.user, post=post
        )

    def create(self, request, *args, **kwargs):

        try:
            post_id = self.kwargs.get("id")
            post = Post.objects.filter( id=post_id ).first()

            if not post:
                return Response(
                    {
                        "success": False,
                        "message": "Post not found"
                    },
                    status=status.HTTP_404_NOT_FOUND
                )

            return super().create( request, *args, **kwargs)

        except Exception as e:

            return Response(
                {
                    "success": False,
                    "message": "Failed to create comment",
                    "error": str(e)
                },
                status=status.HTTP_400_BAD_REQUEST
            )


def health(request):

    try:
        return JsonResponse(
            {
                "status": "ok"
            },
            status=200
        )

    except Exception as e:
        return JsonResponse(
            {
                "status": "error",
                "message": str(e)
            },
            status=500
        )


def readiness(request):

    try:
        Post.objects.exists()

        return JsonResponse(
            {
                "status": "ready"
            },
            status=200
        )

    except Exception as e:
        return JsonResponse(
            {
                "status": "not_ready",
                "message": str(e)
            },
            status=503
        )