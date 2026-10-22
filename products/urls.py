from os.path import basename

from django.urls import path,include
from rest_framework.routers import DefaultRouter

from .views import CategoryViewSet,ProductViewSet,StreamViewSet

router = DefaultRouter()
router.register(r'categories',CategoryViewSet)
router.register(r'products',ProductViewSet)
router.register(r'stream',StreamViewSet,basename="streams")

urlpatterns = [
    path('',include(router.urls)),
]