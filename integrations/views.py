from django.conf import settings
from rest_framework import status
from rest_framework.decorators import api_view,permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from products.models import Product




@api_view(["POST"])
@permission_classes([AllowAny])
def basemarket_sync_stock(request):
    secret = request.headers.get("X-Webhook-Secret")
    if not secret or secret != settings.BASEMARKET_WEBHOOK_SECRET:
        return Response({"detail":"Invalid secret"},status=status.HTTP_403_FORBIDDEN)

    data = request.data
    sku = data.get("sku")
    if not sku:
        return Response({"detail": "sku is required"},status=status.HTTP_400_BAD_REQUEST)
    product,created = Product.objects.update_or_create(
        sku=sku,
        defaults={
            "name": data.get("product_name",sku),
            "price": data.get('price',0),
            "edvirtiser_share": data.get('edvirtiser_share')

        }
    )

    return Response(
        {"ok":True,"created":created, "product_id":product.id,'sku':product.sku},
        status=status.HTTP_200_OK,
    )