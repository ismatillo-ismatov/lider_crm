from django.urls import path,include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from .views import RegisterView,UserManagementViewSet,PaymentRequestViewSet,CustomTokenObtainPairView


router = DefaultRouter()
router.register(r'payments',PaymentRequestViewSet,basename='payments'),
router.register(r'',UserManagementViewSet,basename='users')

urlpatterns = [
    path('register/',RegisterView.as_view(),name="register"),
    path('login/',CustomTokenObtainPairView.as_view(),name="login"),
    path('token/refresh/',TokenRefreshView.as_view(),name='token_refresh'),
    path('',include(router.urls)),
]
