from pip._internal import req
from rest_framework import serializers
from .models import Order,OrderStatusHistory


class OrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = '__all__'

    def update(self,instance,validated_data):
        old_status = instance.status
        order = super().update(instance,validated_data)
        new_status = order.status

        if old_status != new_status:
            request = self.context.get('request')
            user = request.user if request and hasattr(request, 'user') else None

            OrderStatusHistory.objects.create(
                order=order,
                operator=user,
                from_status=old_status,
                to_status=new_status
            )
        return order
