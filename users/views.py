from django.contrib.auth.models import AbstractUser, PermissionsMixin
from django.shortcuts import render
from pip._internal.models import target_python
from rest_framework import generics,viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated,AllowAny
from rest_framework.exceptions import PermissionDenied
from django.db.models import Sum, QuerySet
from rest_framework_simplejwt.views import TokenObtainPairView
from .models import PaymentRequest,User
from .serializers import PaymentRequestSerializer, get_user_available_balance,RegisterSerializer,UserSerializer,CustomTokenObtainPairSerializer




def is_admin_user(user):
    return bool(
        user and user.is_authenticated and (
            getattr(user,'role','') == 'admin' or
            (user.is_superuser and getattr(user, 'role', '') not in ['operator','courier','affiliate'])

        )
    )

class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer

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
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if not is_admin_user(user):
            return User.objects.filter(id=user.id)
        qs = User.objects.all().order_by('-date_joined')
        status_param = self.request.query_params.get('approval_status')
        if status_param:
            qs = qs.filter(approval_status=status_param)
        role_param = self.request.query_params.get('role')
        if role_param:
            qs = qs.filter(role=role_param)
        return qs
    def perform_update(self,serializer):
        if not is_admin_user(self.request.user):
            raise PermissionDenied("Faqat Superadmin foydalanuvchi malumotlarini ozgartira oladi!")
        serializer.save()

    def perform_destroy(self,instance):
        if not is_admin_user(self.request.user):
            raise  PermissionDenied("Faqat SuperAdmin foydalanuvchini o'chira oladi!")
        instance.delete()


    @action(detail=True,methods=['post'])
    def approve(self,request,pk=None):
        if not is_admin_user(request.user):
            raise PermissionDenied("Faqat SuperAdmin foydalanuvchini tasdiqlay oladi")
        target_user = self.get_object()
        target_user.is_active = True
        target_user.approval_status = 'approved'
        target_user.save(update_fields=['is_active','approval_status'])
        return Response({
            "detail": f"foydalanuvchi ({target_user.username} - {target_user.role} movfaqiyatli tasdiqlandi! Endi login qilishingiz mumkun",
            "id": target_user.id,
            "is_active": target_user.is_active,
            "approval_status": target_user.approval_status
        })
    @action(detail=True,methods=['post'])
    def reject(self,request,pk=None):
        if not is_admin_user(request.user):
            raise PermissionDenied("Faqat SuperAdmin rad eta oladi!")
        target_user = self.get_object()
        target_user.is_active = False
        target_user.approval_status = 'rejected'
        target_user.save(update_fields=['is_active','approval_status'])
        return Response({
            "detail": f"Foydalanuvchi ({target_user.username}) sorovi rad etildi",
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

        if is_admin_user(user):
            role_param = self.request.query_params.get('role')
            if role_param:
                qs = qs.filter(user__role=role_param)

            status_param = self.request.query_params.get('status')
            if status_param:
                qs = qs.filter(status=status_param)
            return qs
        return qs.filter(user=user)

    def perform_create(self, serializer):
        user = self.request.user
        serializer.save(user=user, status='pending')
        user.main_balance = get_user_available_balance(user)
        user.save(update_fields=['main_balance'])

    def perform_update(self, serializer):
        user = self.request.user
        if not is_admin_user(user):
            raise PermissionDenied("Faqat Superadmin tolov holatini ozgartira oladi!")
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

    @action(detail=True,methods=['post','patch'])
    def approve(self,request,pk=None):
        if not is_admin_user(request.user):
            raise PermissionDenied("Faqat superadmin sorovni tasdiqlay oladi")
        payment = self.get_object()
        payment.status = "paid"
        payment.save(update_fields=['status'])

        target_user = payment.user
        paid_total = PaymentRequest.objects.filter(
            user = target_user, status='paid'
        ).aggregate(total=Sum('amount'))['total'] or 0
        target_user.paid_amount = paid_total
        target_user.main_balance = get_user_available_balance(target_user)
        target_user.save(update_fields=['paid_amount','main_balance'])
        return Response(self.get_serializer(payment).data)
    @action(detail=True,methods=['post','patch'])
    def reject(self,request,pk=None):
        if not is_admin_user(request.user):
            raise PermissionDenied("Faqat superadmin rad Eta oladi!")
        payment = self.get_object()
        payment.status = 'rejected'
        payment.save(update_fields=['status'])

        target_user= payment.user
        target_user.main_balance = get_user_available_balance(target_user)
        target_user.save(update_fields=['main_balance'])
        return Response(self.get_serializer(payment).data)