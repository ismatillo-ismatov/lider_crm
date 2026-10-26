from django.contrib.auth.models import AbstractUser, PermissionsMixin
from django.shortcuts import render
from rest_framework import generics,viewsets, status
from rest_framework.decorators import action
from rest_framework.generics import _MT_co
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated,AllowAny
from rest_framework.exceptions import PermissionDenied
from django.db.models import Sum, QuerySet

from .models import PaymentRequest,User
from .serializers import PaymentRequestSerializer, get_user_available_balance,RegisterSerializer






class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    permission_classes = [AllowAny]
    serializer_class = RegisterSerializer

    def create(self,request,*args,**kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response({
            "detail": "Royxatdan otish sorovi yuborildi admin tasdiqlagandan song tizimga kirishingiz mumkun .",
            "user_id":user.id,
            "username":user.username,
            "role": user.role,
            "approval_status": user.approval_status
        }, status=status.HTTP_201_CREATED)

class UserManagementViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all().order_by('-date_joined')
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if not (user.is_superuser or getattr(user, 'role', '') == 'admin'):
            return User.objects.filter(id=user.id)
        qs = User.objects.all().order_by('-date_joined')
        status_param = self.request.query_params.get('approval_status')
        if status_param:
            qs = qs.filter(approval_status=status_param)
        role_param = self.request.query_params.get('role')
        if role_param:
            qs = qs.filter(role=role_param)
        return qs
    @action(detail=True,methods=['post'])
    def approve(self,request,pk=None):
        if not (request.user.is_superuser or getattr(request.user, 'role','')== 'admin'):
            raise PermissionDenied("Faqat SuperAdmin foydalanuvchini tasdiqlay oladi")
        target_user = self.get_object()
        target_user.is_active = True
        target_user.save(update_fields=['is_active','approval_status'])
        return Response({
            "detail": f"foydalanuvchi ({target_user.username} - {target_user.role} movfaqiyatli tasdiqlandi! Endi login qilishingiz mumkun",
            "id": target_user.id,
            "is_active": target_user.is_active,
            "approval_status": target_user.approval_status
        })
    @action(detail=True,methods=['post'])
    def reject(self,request,pk=None):
        if not (request.user.is_superuser or getattr(request.user, 'role','')== 'admin'):
            raise PermissionDenied("Faqat SuperAdmin rad eta oladi!")
        target_user = self.get_object()
        target_user.is_active = False
        target_user.approval_status = 'rejected'
        target_user.save(update_fields=['is_active','approval_status'])
        return Response({
            "detail": f"Foydalanuvchi ({target_user.username} sorovi rad etildi",
            "id": target_user.id,
            "is_active":target_user.is_active,
            "approval_status": target_user.approval_status
        })

class PaymentRequestViewSet(viewsets.ModelViewSet):
    serializer_class = PaymentRequestSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = PaymentRequest.objects.select_related('user').order_by('-created_at')

        if user.is_superuser or getattr(user,'role','') == 'admin':
            role_param = self.request.query_params.get('role')
            if role_param:
                qs = qs.filter(user__role=role_param)

            status_param = self.request.query_params.get('status')
            if status_param:
                qs = qs.filter(user__role=role_param)
            return qs
        return qs.filter(user=user)

    def perform_create(self, serializer):
        user = self.request.user
        instance = serializer.save(user=user, status='pending')
        user.main_balance = get_user_available_balance(user)
        user.save(update_fields=['main_balance'])

    def perform_update(self, serializer):
        user = self.request.user
        if not (user.is_superuser or getattr(user, 'role','') == 'admin'):
            raise PermissionDenied("Faqat Superadmin tolov hoaltini ozgartira oladi!")
        old_status = self.get_object().status
        updated_payment = serializer.save()
        new_status = updated_payment.status

        if old_status != new_status:
            target_user = updated_payment.user
            paid_total = PaymentRequest.objects.filter(
                user=target_user,status='paid'
            ).aggregate(total=Sum('amount'))['total'] or 0
            target_user.paid_amount = paid_total
            target_user.main_balance = get_user_available_balance(target_user)
            target_user.save(update_fields=['paid_amount', 'main_balance'])
