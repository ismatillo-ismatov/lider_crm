from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import Order,OrderStatusHistory
from .serializers import OrderSerializer,OrderStatusHistorySerializer

from .permissions import IsOperatorOrCourier


class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated,IsOperatorOrCourier]

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser or user.is_staff:
            return Order.objects.all().order_by('-created_at')
        if user.groups.filter(name='Kuryer').exists():
            return Order.objects.filter(courier=user).order_by('-created_at')
        if user.groups.filter(name='Operator').exists():
            return Order.objects.all().order_by('-created_at')

        return Order.objects.none()

    def perform_create(self,serializer):
        serializer.save(operator=self.request.user)

    def perform_update(self,serializer):
        instance = self.get_object()
        old_status = instance.status
        update_order = serializer.save()

        if old_status != update_order.status:
            OrderStatusHistory.objects.create(
                order=update_order,
                operator=self.request.user,
                from_status=old_status,
                to_status=update_order.status
            )


class OrderHistoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = OrderStatusHistory.objects.all().order_by('-changed_at')
    serializer_class = OrderStatusHistorySerializer
    permission_classes = [IsAuthenticated,IsOperatorOrCourier]

