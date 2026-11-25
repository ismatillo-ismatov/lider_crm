from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Sum, Count,Q
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated,AllowAny
from .models import Order,OrderStatusHistory
from .serializers import OrderSerializer,OrderStatusHistorySerializer
from products.models import Stream
from .permissions import IsOperatorOrCourier
from users.models import PaymentRequest
from django.db import transaction
from integrations.services import notify_basemarket_order_status


class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all().order_by('-created_at')
    serializer_class = OrderSerializer

    def get_permissions(self):
        if self.action == 'create':
            return [AllowAny()]
        return [IsAuthenticated()]


    def get_queryset(self):
        user = self.request.user
        qs = Order.objects.select_related('product','stream','operator','courier').order_by('-created_at')
        role = getattr(user,'role','')
        if user.is_superuser or role == 'admin':
            pass
        elif role == 'operator':
            qs = qs.filter(Q(status='new', operator__isnull=True) | Q(operator=user))
        elif role == 'courier':
            qs = qs.filter(Q(status='ready',courier__isnull=True) | Q(courier=user))
        else:
            qs = qs.filter(stream__user=user)

        status_param = self.request.query_params.get('status')
        if status_param:
            qs = qs.filter(status=status_param)

        search_param = self.request.query_params.get('search') or self.request.query_params.get('keyword')
        if search_param:
            qs = qs.filter(
                Q(customer_name__icontains=search_param) |
                Q(customer_phone__icontains=search_param) |
                Q(id__icontains=search_param)
            )
        from_date = self.request.query_params.get('from_date')
        to_date = self.request.query_params.get('to_date')
        if from_date:
            qs = qs.filter(created_at__date__gte=from_date)
        if to_date:
            qs = qs.filter(created_at__date__lte=to_date)
        return qs




    def perform_create(self,serializer):
        if self.request.user.is_authenticated and getattr(self.request.user, 'role', '') in ['operator','oprator','admin']:
            serializer.save(operator=self.request.user)
        else:
            serializer.save()

    def perform_update(self,serializer):
        instance = self.get_object()
        old_status = instance.status
        user = self.request.user
        role = getattr(user,'role','')
        extra_kwargs = {}
        if role in ['operator','oprator'] and instance.operator is None:
            extra_kwargs['operator']  = user

        if role == 'courier' and instance.courier is None:
            extra_kwargs['courier'] = user

        updated_order = serializer.save(**extra_kwargs)
        new_status = updated_order.status
        if old_status != new_status:
            op = user if user.is_authenticated else None
            OrderStatusHistory.objects.create(
                order=updated_order,
                from_status=old_status,
                operator=op,
                to_status=new_status
            )
            transaction.on_commit(
                lambda: notify_basemarket_order_status(updated_order)
            )


class OrderHistoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = OrderStatusHistory.objects.all().order_by('-changed_at')
    serializer_class = OrderStatusHistorySerializer
    permission_classes = [IsAuthenticated,IsOperatorOrCourier]


class DashboardStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self,request):
        user = request.user
        role = getattr(user,'role','')
        if user.is_superuser or role == 'admin':
            orders_qs = Order.objects.all()
            streams_qs = Stream.objects.all()
            payments_qs = PaymentRequest.objects.all()
        else:
            orders_qs = Order.objects.filter(stream__user=user)
            streams_qs = Stream.objects.filter(user=user)
            payments_qs = PaymentRequest.objects.filter(user=user)

        from_date = request.query_params.get('from_date')
        to_date = request.query_params.get('to_date')
        if from_date:
            orders_qs = orders_qs.filter(created_at__date__gte=from_date)
        if to_date:
            orders_qs = orders_qs.filter(created_at__date__lte=to_date)
        total_streams =streams_qs.count()
        total_views = streams_qs.aggregate(total=Sum('views'))['total'] or 0
        earned_balance = orders_qs.filter(
            status__in=['delivered','archived']
        ).aggregate(
            total=Sum('product__edvirtiser_share')
        )['total'] or 0.00
        pending_payouts = payments_qs.filter(
            status='pending'
        ).aggregate(total=Sum('amount'))['total']  or 0.00
        paid_amount = payments_qs.filter(
            status='paid'
        ).aggregate(total=Sum('amount'))['total'] or 0.00
        hold_balance = orders_qs.filter(
            status__in=['new','accepted','ready','delivering','later','hold','callback']
        ).aggregate(total=Sum('product__edvirtiser_share'))['total'] or 00
        main_balance = float(earned_balance) - float(pending_payouts) - float(paid_amount)


        status_counts = orders_qs.values('status').annotate(count=Count('id'))
        counts_dict = {item['status']: item['count'] for item in status_counts}
        total_orders = orders_qs.count()


        data = {
            'role': 'superadmin' if (user.is_superuser or role == "admin") else role,
            "username": user.username,
            "filters":{
                "from_date":from_date,
                "to_date":to_date,
            },
            'streams_summary': {
                "total_streams":total_streams,
                "total_views":total_views,
            },
            "statistics": {
                "total_orders": total_orders,
                "new_orders": counts_dict.get('new', 0),
                "accepted_orders":counts_dict.get('accepted',0),
                "ready_orders": counts_dict.get('ready', 0),
                "deliveriting_orders": counts_dict.get('delivering', 0),
                "deliverited_orders": counts_dict.get('delivered', 0),
                "later_orders": counts_dict.get('later', 0),
                "callback_orders": counts_dict.get('callback', 0),
                "archived_orders": counts_dict.get('archived', 0),
                "returned_orders": counts_dict.get('returned', 0),
                "hold_orders": counts_dict.get('hold', 0),
                "canceled_orders": counts_dict.get('canceled',0),
            },
            "finances": {
                "main_balance": round(main_balance),
                "hold_balance": float(hold_balance),
                "earned_balance":float(earned_balance),
                "paid_amount": float(paid_amount),
                "pending_payout": float(pending_payouts)
            }
        }
        return Response(data)

