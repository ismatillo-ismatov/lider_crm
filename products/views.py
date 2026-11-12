from django.shortcuts import get_object_or_404
from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticatedOrReadOnly,IsAuthenticated,AllowAny
from rest_framework.decorators import action
from rest_framework.response import Response
from django.core.cache import cache
from django.db.models import F
from .models import Category,Product,Stream
from .serializers import CategorySerializer,ProductSerializer,StreamSerializer

def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR') or '127.0.0.1'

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
        if getattr(self,'action',None) == 'visit':
            return Stream.objects.all()
        user = self.request.user
        if not user or not user.is_authenticated:
            return Stream.objects.none()
        if user.is_superuser or getattr(user,'role','') == 'admin':
            return Stream.objects.all().order_by('-created_at')
        return Stream.objects.filter(user=user).order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True,methods=['post','get'],permission_classes=[AllowAny])
    def visit(self,request,pk=None):
        stream = get_object_or_404(Stream,pk=pk)
        ip = get_client_ip(request)
        cache_key = f"stream-visit_{stream.id}_{ip}"
        if not cache.get(cache_key):
            Stream.objects.filter(id=stream.id).update(views=F('views') + 1)
            stream.refresh_from_db()
            cache.set(cache_key,True,timeout=86400)
        return  Response({
            "stream_id": stream.id,
            "product_id": stream.product_id,
            "views": stream.views
        },status=status.HTTP_200_OK)

