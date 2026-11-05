from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticatedOrReadOnly,IsAuthenticated,AllowAny
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import F
from .models import Category,Product,Stream
from .serializers import CategorySerializer,ProductSerializer,StreamSerializer

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticatedOrReadOnly]


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]


class StreamViewSet(viewsets.ModelViewSet):
    serializer_class = StreamSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser:
            return Stream.objects.all().order_by('-created_at')
        return Stream.objects.filter(user=user).order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True,methods=['post'],permission_classes=[AllowAny])
    def visit(self,request,pk=None):
        stream = Stream.objects.filter(pk=pk).first()
        if not stream:
            return Response({"detail": "Oqim topilmadi"},status=404)
        stream.views = F('views') + 1
        stream.save(update_fields=['views'])
        stream.refresh_from_db()
        return  Response({
            "stream_id": stream.id,
            "product_id": stream.product_id,
            "views": stream.views
        })

