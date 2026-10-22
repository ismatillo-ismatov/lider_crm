from django.contrib.auth.models import PermissionsMixin, AbstractUser
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Sum, Count
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated,AllowAny
from .models import Order,OrderStatusHistory,Stream
from .serializers import OrderSerializer,OrderStatusHistorySerializer

from .permissions import IsOperatorOrCourier


class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all().order_by('-created_at')
    serializer_class = OrderSerializer

    def get_permissions(self):
        if self.action == 'create':
            return [AllowAny()]
        return [IsAuthenticated()]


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
        if self.request.user.is_authenticated:
            serializer.save(operator=self.request.user)
        else:
            serializer.save()

    def perform_update(self,serializer):
        instance = self.get_object()
        old_status = instance.status
        updated_order = serializer.save()
        new_status = updated_order.status

        if old_status != new_status:
            op = self.request.user if self.request.user.is_authenticated else None
            OrderStatusHistory.objects.create(
                order=updated_order,
                operator=op,
                from_status=old_status,
                to_status=new_status
            )


class OrderHistoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = OrderStatusHistory.objects.all().order_by('-changed_at')
    serializer_class = OrderStatusHistorySerializer
    permission_classes = [IsAuthenticated,IsOperatorOrCourier]


class DashboardStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self,request):
        user = request.user
        if user.is_superuser:
            orders_qs = Order.objects.all()
            streams_qs = Stream.objects.all()
        else:
            orders_qs = Order.objects.filter(stream__user=user)
            streams_qs = Stream.objects.filter(user=user)

        status_counts = orders_qs.values('status').annotate(count=Count('id'))
        counts_dict = {item['status']: item['count'] for item in status_counts}
        total_orders = orders_qs.count()
        total_streams = streams_qs.aggregate(total=Sum('views'))['total'] or 0
        total_views = streams_qs.aggregate(total=Sum('views'))['total'] or 0

        hold_balance = orders_qs.filter(
            status__in=['new','ready','delivering','hold']
        ).aggregate(
            total=Sum('product__edvirtiser_share')
        )['total'] or 0.00
        main_balance = orders_qs.filter(
            status='archived'
        ).aggregate(
            total=Sum('product__edvirtiser_share')
        )['total'] or 0.00

        data = {
            'role': 'superadmin' if user.is_superuser else 'affiliate',
            "username": user.username,
            'streams_summary': {
                "total_streams":total_streams,
                "total_views":total_views,
            },
            "statistics": {
                "total_orders": total_orders,
                "new_orders": counts_dict.get('new', 0),
                "deliveriting_orders": counts_dict.get('delivering', 0),
                "ready_orders": counts_dict.get('ready', 0),
                "hold_orders": counts_dict.get('hold', 0),
                "archived_orders": counts_dict.get('archived', 0),
                "returned_orders": counts_dict.get('returned', 0),
            },
            "finances": {
                "main_balances": float(main_balance),
                "hold_balance": float(hold_balance)
            }
        }


        return Response(data)