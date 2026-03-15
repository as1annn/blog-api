from rest_framework import status, viewsets
from rest_framework.response import Response

from apps.users.serializers import RegisterSerializer

from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.utils.translation import gettext_lazy as _
from rest_framework import generics, permissions, status
from rest_framework.response import Response

from .serializers import UpdateLanguageSerializer, UpdateTimezoneSerializer
from drf_spectacular.utils import extend_schema, OpenApiExample, OpenApiResponse

class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        u = request.user
        return Response({
            "id": u.id,
            "email": u.email,
            "first_name": u.first_name,
            "last_name": u.last_name,
        })



class RegisterViewSet(viewsets.ViewSet):
    """
    POST /api/auth/register/
    """

    def create(self, request):
        serializer = RegisterSerializer(data=request.data)

        if serializer.is_valid():
            user = serializer.save()
            return Response(
                {
                    "message": "User registered successfully",
                    "email": user.email,
                    "id": user.id,
                },
                status=status.HTTP_201_CREATED,
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

from .throttles import AuthThrottle

class RegisterViewSet(viewsets.ViewSet):
    throttle_classes = [AuthThrottle]
    ...



class UpdateLanguageView(generics.GenericAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = UpdateLanguageSerializer

    def patch(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        request.user.preferred_language = serializer.validated_data["preferred_language"]
        request.user.save(update_fields=["preferred_language"])

        return Response(
            {"detail": _("Language updated successfully.")},
            status=status.HTTP_200_OK,
        )


class UpdateTimezoneView(generics.GenericAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = UpdateTimezoneSerializer

    def patch(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        request.user.timezone = serializer.validated_data["timezone"]
        request.user.save(update_fields=["timezone"])

        return Response(
            {"detail": _("Timezone updated successfully.")},
            status=status.HTTP_200_OK,
        )

    @extend_schema(
        tags=["Auth"],
        summary="Update preferred language",
        description=(
                "Updates the authenticated user's preferred language. "
                "Authentication is required. "
                "Supported languages: en, ru, kk."
        ),
        request=UpdateLanguageSerializer,
        responses={
            200: OpenApiResponse(description="Language updated successfully"),
            400: OpenApiResponse(description="Validation error"),
            401: OpenApiResponse(description="Authentication required"),
            403: OpenApiResponse(description="Forbidden"),
            429: OpenApiResponse(description="Too many requests"),
        },
        examples=[
            OpenApiExample(
                "Request example",
                value={"preferred_language": "ru"},
                request_only=True,
            ),
            OpenApiExample(
                "Response example",
                value={"detail": "Язык успешно обновлён."},
                response_only=True,
            ),
        ],
    )
    class UpdateLanguageView(generics.GenericAPIView):
        @extend_schema(
            tags=["Auth"],
            summary="Update timezone",
            description=(
                    "Updates the authenticated user's timezone. "
                    "Timezone must be a valid IANA timezone identifier."
            ),
            request=UpdateTimezoneSerializer,
            responses={
                200: OpenApiResponse(description="Timezone updated successfully"),
                400: OpenApiResponse(description="Validation error"),
                401: OpenApiResponse(description="Authentication required"),
                403: OpenApiResponse(description="Forbidden"),
                429: OpenApiResponse(description="Too many requests"),
            },
            examples=[
                OpenApiExample(
                    "Request example",
                    value={"timezone": "Asia/Almaty"},
                    request_only=True,
                ),
                OpenApiExample(
                    "Response example",
                    value={"detail": "Timezone updated successfully."},
                    response_only=True,
                ),
            ],
        )
        class UpdateTimezoneView(generics.GenericAPIView):