from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Sum, Count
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


class DashboardStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self,request):
        status_counts = Order.objects.values('status').annotate(count=Count('id'))
        counts_dict = {item['status']: item['count'] for item in status_counts}
        total_orders = Order.objects.count()
        hold_balance = Order.objects.filter(
            status__in=['new','ready','delivering','hold']
        ).aggregate(
            total=Sum('product__edvirtiser_share')
        )['total'] or 0.00

        main_balance = Order.objects.filter(
            status=['archived']
        ).aggregate(
            total=Sum('product__edvirtiser_share')
        )['total'] or 0.00

        data = {
            "statistics": {
                "total_orders": total_orders,
                "new_orders": counts_dict.get('new',0),
                "deliveriting_orders": counts_dict.get('delivering',0),
                "ready_orders": counts_dict.get('ready',0),
                "hold_orders": counts_dict.get('hold',0),
                "archived_orders": counts_dict.get('archived',0),
                "returned_orders": counts_dict.get('returned',0),
            },
            "finances": {
                "main_balances": float(main_balance),
                "hold_balance": float(hold_balance)

            }
        }
        return Response(data)