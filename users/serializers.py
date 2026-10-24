from rest_framework import serializers
from  django.db.models import Sum
from .models import User,PaymentRequest
from orders.models import Order

def get_user_available_balance(user):
    earned = Order.objects.filter(
        stream__user=user,
        status__in=['delivered','archived']
    ).aggregate(tatol=Sum('product__edvirtiser_share'))['total'] or 0

    used = PaymentRequest.objects.filter(
        user=user,
        status__in=['pending','paid'] or 0
    ).aggregate(total=Sum('amount'))['total'] or 0
    return  float(earned) - float(used)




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
                    "amount" f"Balansizga yeratlik mablag yoq mavjud balans: {available}"
                })
