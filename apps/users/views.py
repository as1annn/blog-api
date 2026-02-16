from rest_framework import status, viewsets
from rest_framework.response import Response

from apps.users.serializers import RegisterSerializer

from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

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
