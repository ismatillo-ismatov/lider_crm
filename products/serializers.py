from rest_framework import serializers
from .models import Category,Product,Stream


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['name_uz','name_ru','name_en','image']



class ProductSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all(),write_only=True)

    class Meta:
        model = Product
        fields = ['id','category','category_id','name_uz','description','image','price','edvirtiser_share','is_active']



class StreamSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name_uz",read_only=True)

    class Meta:
        model = Stream
        fields = ['id','name','product','product_name','user','views','created_at',]
        read_only_fields = ['user','views','created_at']


