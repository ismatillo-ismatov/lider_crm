from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import Order
from .serializers import OrderSerializer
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