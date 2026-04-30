from django.conf import settings
from myapp.models import Product, Gallery
from rest_framework import status, viewsets
from rest_framework.response import Response
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.views import (TokenObtainPairView,
                                            TokenRefreshView)

from .serializers import CookieTokenRefreshSerializer, ProductSerializer, GallerySerializer


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer


class GalleryViewSet(viewsets.ModelViewSet):
    queryset = Gallery.objects.all()
    serializer_class = GallerySerializer

    def create(self, request, *args, **kwargs):
        print(request.data)  # mostra o que chegou

        serializer = self.get_serializer(data=request.data)

        if not serializer.is_valid():
            print(serializer.errors)  # mostra o erro real
            return Response(serializer.errors, status=400)

        serializer.save()
        return Response(serializer.data, status=201)

class CustomTokenObtainPairView(TokenObtainPairView):
    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        if response.status_code == 200:
            access_token = response.data.get("access")
            refresh_token = response.data.get("refresh")

            # Configura o cookie httpOnly
            response.set_cookie(
                key="access_token",
                value=access_token,
                httponly=True,
                secure=settings.SECURE_COOKIE,
                samesite="Lax",  # ou 'Strict' conforme necessidade
                max_age=3600,
                path="/"
            )

            response.set_cookie(
                key="refresh_token",
                value=refresh_token,
                httponly=True,
                secure=settings.SECURE_COOKIE, 
                samesite="Lax",
                max_age=30 * 24 * 60 * 60,  # 30 dias
            )
        return response


class CustomTokenRefreshView(TokenRefreshView):
    serializer_class = CookieTokenRefreshSerializer
