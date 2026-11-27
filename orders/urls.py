from django.urls import path,include
from rest_framework.routers import DefaultRouter
from orders.views import OrderViewSet,OrderHistoryViewSet,DashboardStatusView
from .post_control import PostControlLoginView,PostControlQrFindView,PostControlStatusUpdateView

router = DefaultRouter()
router.register(r'orders',OrderViewSet,basename="order")
router.register(r'history',OrderViewSet,basename="history")

urlpatterns = [
    path('dashboard/',DashboardStatusView.as_view(),name="dashboard"),

    path('post-control/auth/login/',PostControlLoginView.as_view(),name="post_control_login"),
    path('post-control/qrorder/find/',PostControlQrFindView.as_view(),name="post_control_qr_find"),
    path('post-control/orders/<int:order_id>/status/',PostControlStatusUpdateView.as_view(),name="post_control_status"),
    path('',include(router.urls))
]