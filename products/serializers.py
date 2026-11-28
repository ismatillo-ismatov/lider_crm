from rest_framework import serializers
from .models import Category,Product,Stream,ProductImage


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['name_uz','name_ru','name_en','image']




class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ['id','image']


class ProductSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all(),source='category',write_only=True)
    images = ProductImageSerializer(many=True,read_only=True)

    uploaded_images = serializers.ListField(child=serializers.ImageField(),write_only=True,required=False)


    class Meta:
        model = Product
        fields = ['id','category','category_id','name_uz','description','image','images','uploaded_images','price','edvirtiser_share','is_active']

    def create(self,validated_data):
        uploaded_images = validated_data.pop('uploaded_images',[])
        product = super().create(validated_data)
        for img in uploaded_images:
            ProductImage.objects.create(product=product,image=img)
        return product






class StreamSerializer(serializers.ModelSerializer):
    edvirtiser_share = serializers.ReadOnlyField(source='product.edvirtiser_share')
    product_name = serializers.CharField(source="product.name_uz",read_only=True)
    product_price = serializers.ReadOnlyField(source='product.price')

    class Meta:
        model = Stream
        # fields = ['__all__']
        fields = ['id','name','product','product_name','product_price','edvirtiser_share','user','views','created_at',]
        read_only_fields = ['user','views','created_at']


