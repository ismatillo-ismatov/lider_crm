from rest_framework import serializers

from products.models import Stream
from .models import Order,OrderStatusHistory


class OrderStatusHistorySerializer(serializers.ModelSerializer):
    operator_name = serializers.CharField(source='operator.username',read_only=True)

    class Meta:
        model = OrderStatusHistory
        fields = ['id','order','operator','operator_name','to_status','changed_at']
        read_only_fields = ['operator','from_status','to_status']



class OrderSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name_uz',read_only=True,default=None)
    stream_name = serializers.CharField(source='stream.name',read_only=True,default=None)
    advertiser_username = serializers.CharField(source='stream.user.username',read_only=True,default=None)
    operator_username = serializers.CharField(source='operator.username',read_only=True,default=None)
    courier_username = serializers.CharField(source='courier.username',read_only=True,default=None)

    class Meta:
        model = Order
        fields = [
            'id','customer_name','customer_phone','product','price',
            'stream','stream_name',
            'product_name',
            'status','operator','operator_username','courier','courier_username',
            'created_at','updated_at','advertiser_username',
            'qr_code','region','district','address','comment',
        ]
        read_only_fields =['created_at','updated_at','qr_code','courier_reward','operator_reward']

    def create(self,validated_data):
        stream = validated_data.get('stream')
        product = validated_data.get('product')

        if stream and not product:
            product = stream.product
            validated_data['product'] = product

        if product and not validated_data.get('price'):
            validated_data['price'] = product.price

        return super().create(validated_data)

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
