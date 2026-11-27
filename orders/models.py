from django.db import models
from django.contrib.auth import get_user_model
from products.models import Product,Stream
import uuid
# Create your models here.

User = get_user_model()

class Order(models.Model):
    STATUS_CHOICES = (
        ('new', 'Yangi buyurtmalar'),
        ('accepted', 'Qabul qilingan'),
        ('ready', 'Dastabkaga tayyor'),
        ('delivering', 'Yetkazilmoqda'),
        ('delivered', 'Yetkazib berilgan'),
        ('later', ' Kegin oladi'),
        ('hold', 'Hold'),
        ('calback','Qayta aloqa'),
        ('archived','Arxiv'),
        ('returned', 'Qaytib kelgan'),
        ('canceled','Bekor qilingan'),
    )
    customer_name = models.CharField(max_length=255,verbose_name="Mijoz ismi")
    customer_phone = models.CharField(max_length=20,verbose_name="Telefom raqam")
    product = models.ForeignKey(Product,on_delete=models.SET_NULL,null=True,related_name="orders",verbose_name="Mahsulotlar")
    stream = models.ForeignKey(Stream,on_delete=models.SET_NULL,null=True,blank=True,related_name='orders',verbose_name='Qaysi oqimdan kelgan')
    price = models.DecimalField(max_digits=12,decimal_places=2,default=0,verbose_name="Narxi")
    status = models.CharField(max_length=20,choices=STATUS_CHOICES,default='new',verbose_name="Holati")
    operator = models.ForeignKey(User,on_delete=models.SET_NULL,null=True,blank=True,related_name="operator_orders",verbose_name="Operator")
    courier = models.ForeignKey(User,on_delete=models.SET_NULL,null=True,blank=True,related_name="courier_orders",verbose_name="Kuryer")
    courier_reward = models.DecimalField(max_digits=12,decimal_places=2,default=0,verbose_name="Kuryer ulushi")
    operator_reward = models.DecimalField(max_digits=12,decimal_places=2,default=0,verbose_name="operator ulushi")
    created_at = models.DateTimeField(auto_now_add=True,verbose_name="Yaratilgan vaqt")
    updated_at = models.DateTimeField(auto_now=True,verbose_name="Yangilangan vaqt")
    qr_code = models.CharField(max_length=64,unique=True,blank=True,null=True,verbose_name="QR kod")
    region = models.CharField(max_length=20,blank=True,default="",verbose_name="Viloyat (SOATO)")
    district = models.CharField(max_length=20,blank=True,default="",verbose_name="Tuman (SOATO)")
    address = models.TextField(blank=True,default="",verbose_name="Manzil")
    comment = models.TextField(blank=True,default="",verbose_name="Izoh")


    def save(self,*args,**kwargs):
        if not self.qr_code:
            self.qr_code = f"LIDER-{uuid.uuid4().hex[:8].upper()}"
        if self.status in ['delivered','archived']:
            settings = SystemSettings.get_settings()
            if self.courier and self.courier_reward == 0:
                self.courier_reward = settings.courier_reward
            if self.operator and self.operator_reward == 0:
                self.operator_reward = settings.operator_reward
        super().save(*args,**kwargs)

    def __str__(self):
        return f"Buyurtma #{self.id} - {self.customer_name}"

    class Meta:
        verbose_name = "Buyurtma"
        verbose_name_plural = "Buyurtmalar"


class OrderStatusHistory(models.Model):
    order = models.ForeignKey(Order,on_delete=models.CASCADE,related_name="status_history",verbose_name="Buyurtmalar")
    operator = models.ForeignKey(User,on_delete=models.SET_NULL,null=True,verbose_name="O'zgartirilgan hodim")
    from_status = models.CharField(max_length=20,verbose_name="Oldingi holat")
    to_status = models.CharField(max_length=20,verbose_name="Yangi holat")
    changed_at = models.DateTimeField(auto_now_add=True,verbose_name="O'zgartirilgan vaqt")

    def __str__(self):
        return f"{self.order.id} holati {self.to_status} ga o'zgardi"

    class Meta:
        verbose_name = "Holat tarixi"
        verbose_name_plural = "Holatlar tarixi"



class SystemSettings(models.Model):
    courier_reward = models.DecimalField(max_digits=12,decimal_places=2,default=30000,verbose_name="Kulyer Ulushi (1 ta buyurtma uchun")
    operator_reward = models.DecimalField(max_digits=12,decimal_places=2,default=4000,verbose_name="Operator Ulushi (1 ta buyurtma uchun")

    def __str__(self):
        return f"Tizim sozlamasi (Kulyer: {self.courier_reward},operator{self.operator_reward} so'm"

    class Meta:
        verbose_name = "Tizim sozlamalari"
        verbose_name_plural = "Tizim sozlamalari"

    @classmethod
    def get_settings(cls):
        obj,_ = cls.objects.get_or_create(pk=1)
        return obj
