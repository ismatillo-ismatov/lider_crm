from rest_framework_simplejwt.serializers import TokenBlacklistSerializer, TokenObtainPairSerializer
from rest_framework.exceptions import AuthenticationFailed
from rest_framework import serializers
from  django.db.models import Sum
from .models import User,PaymentRequest
from orders.models import Order

def get_user_available_balance(user):
    if user.role == 'courier':
        earned = Order.objects.filter(
            courier=user,
            status__in=['delivered','archived']
    ).aggregate(total=Sum('courier_reward'))['total'] or 0
    elif user.role == 'operator':
        earned = Order.objects.filter(
            operator=user,
            status__in=['delivered','archived']
        ).aggregate(total=Sum('operator_reward'))['total'] or 0
    else:
        earned = Order.objects.filter(
            stream__user=user,
            status__in=['delivered','archived']
    ).aggregate(total=Sum('product__edvirtiser_share'))['total'] or 0

    used = PaymentRequest.objects.filter(
        user=user,
        status__in=['pending','paid']
    ).aggregate(total=Sum('amount'))['total'] or 0
    return  float(earned) - float(used)


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True,min_length=5)
    class Meta:
        model = User
        fields = ['id','username','password','first_name','last_name','phone_number','role','region']

    def validate_role(self,value):
        if value == 'admin':
            raise serializers.ValidationError("Admin rolida ro'yhatdan otishi mumkun emas!")
        return value

    def create(self,validated_data):
        password = validated_data.pop('password')
        user = User(
            **validated_data,
            is_active=False,
            approval_status='pending'
        )
        user.set_password(password)
        user.save()
        return user
class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self,attrs):
        username = attrs.get(self.username_field)
        password = attrs.get('password')

        user = User.objects.filter(username=username).first()

        if user and user.check_password(password):
            if not user.is_superuser:
                if user.approval_status == 'pending':
                    raise AuthenticationFailed("Hisobingiz hali superadmin tomanidan tasdiqlanmadi tasdiqni kuting")
                if user.approval_status == 'reject' or not user.is_active:
                    raise AuthenticationFailed("sizning royxatdan otish sorovingiz admin tomonidan rad etilgan!")

        data = super().validate(attrs)
        data['id'] = self.user.id
        data['role'] = 'admin' if self.user.is_superuser else self.user.role
        data['username'] = self.user.username
        return data

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'id','username','first_name','last_name',
            'phone_number','role','region',
            'is_active','approval_status',
            'main_balance','paid_amount'
        ]
        read_only_fields = ['main_balance','paid_amount']



class PaymentRequestSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username',read_only=True)
    user_role = serializers.CharField(source='user.role',read_only=True)
    class Meta:
        model = PaymentRequest
        fields = [
            'id','user','username','user_role',
            'card_number','card_holder','amount',
            'status','admin_comment',
            'created_at','updated_at'
        ]
        read_only_fields = ['user','created_at','updated_at']

    def validate_card_number(self,value):
        clean_card = value.replace(' ','').replace('-','')
        if not clean_card.isdigit() or len(clean_card) != 16:
            raise serializers.ValidationError("Karta raqami aniq 16 ta raqamdan iborat bolishi kerak!")
        return clean_card

    def validate(self,attrs):
        request = self.context.get('request')
        if self.instance is None and request and request.user:
            amount = float(attrs.get('amount',0))
            if amount <= 0:
                raise serializers.ValidationError({"amount":"Summa 0 dan katta bo'lishi kerak!"})
            available = get_user_available_balance(request.user)
            if amount > available:
                raise serializers.ValidationError({
                    "amount": f"Balansizga yetarlik mablag yoq mavjud balans: {available}"
                })
        return attrs