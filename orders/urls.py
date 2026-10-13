from django.urls import path,include
from rest_framework.routers import DefaultRouter
from orders.views import OrderViewSet

router = DefaultRouter()
router.register(r'orders',OrderViewSet,basename="order")
router.register(r'history',OrderViewSet,basename="history")

urlpatterns = [
    path('',include(router.urls))
]