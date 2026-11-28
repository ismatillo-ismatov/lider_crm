from multiprocessing import resource_tracker

from django.contrib.auth import authenticate
from rest_framework import status
from rest_framework.permissions import AllowAny,IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from .models import Order,OrderStatusHistory

STATUS_MAP = {
    'completed': 'delivered',
    'delivered': 'delivered',
    'cancelled': 'canceled',
    'returned': 'returned',
    'pending': 'delivering',
    'paid': 'delivered'
}


class PostControlLoginView(APIView):
    permission_classes = [AllowAny]

    def post(self,request):
        username = request.data.get('username')
        password = request.data.get('password')

        if not username or not password:
            return Response(
                {"message": "username va password majburiy"},
                status=status.HTTP_400_BAD_REQUEST
            )
        user = authenticate(username=username,password=password)
        if not user or not user.is_active:
            return Response(
                {"message": "Login yoki parol notogri"},
                status=status.HTTP_401_UNAUTHORIZED
            )

        refresh = RefreshToken.for_user(user)
        return Response({"token": str(refresh.access_token)}, status=status.HTTP_200_OK)

class PostControlQrFindView(APIView):
    permission_classes = [AllowAny]

    def post(self,request):
        qr_code = request.data.get('qr_code')
        if not qr_code:
            return Response(
                {"message": "qr_code kiritilmadi"},
                status=status.HTTP_400_BAD_REQUEST
            )

        order = Order.objects.select_related('product').filter(qr_code=qr_code).first()
        if not order:
            return Response(
                {"message": "Buyurtma topilmadi","error":"Not Found"},
                status=status.HTTP_404_NOT_FOUND
            )
        items = []
        if order.product:
            items.append({
                "name": order.product.name_uz,
                "quantity": 1,
                "price": float(order.price),
            })

        data = {
            "id": order.id,
            "qrCode": order.qr_code,
            "full_name": order.customer_name,
            "phone": order.customer_phone,
            "additional": "",
            "region": order.region,
            "district": order.district,
            "address": order.address,
            "comment": order.comment,
            "total_price": float(order.price),
            "delivery_price": 0,
            "items": items,
            "created_at": order.created_at
        }
        return Response(data,status=status.HTTP_200_OK)


class PostControlStatusUpdateView(APIView):
    permission_classes = [IsAuthenticated]

    def _update_status(self,request,order_id):
        incoming_status = request.data.get('status')
        if not incoming_status:
            return Response(
                {"message": "status kiritilmadi"}
            )
        mapped_status = STATUS_MAP.get(incoming_status)
        if not mapped_status:
            return Response(
                {"message": f"Invalid status value: {incoming_status}"},
                status=status.HTTP_400_BAD_REQUEST
            )

        order = Order.objects.filter(id=order_id).first()
        if not order:
            return Response(
                {"message": "order not fount"},
                status=status.HTTP_404_NOT_FOUND
            )
        old_status = order.status
        if old_status != mapped_status:
            order.status = mapped_status
            order.save()

            OrderStatusHistory.objects.create(
                order=order,
                operator=request.user,
                from_status=old_status,
                to_status=mapped_status,
            )
        return Response(
            {"success": True, "message": "Status yangilandi"},
            status=status.HTTP_200_OK
        )
    def put(self,request,order_id):
        return self._update_status(request,order_id)

    def patch(self,request,order_id):
        return self._update_status(request,order_id)

    def post(self,request,order_id):
        return self._update_status(request, order_id)
