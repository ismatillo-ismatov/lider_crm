from django.db import models
from django.contrib.auth.models import AbstractUser
# Create your models here.

class User(AbstractUser):
    ROLE_CHOICES = (
    ('admin','Admin'),
    ('operator','Operator'),
    ('courier','Kuryer'),
    ('affiliete','Reklamachi (Targetolog)'),
    )
    APPROVAL_CHOICES = (
        ('pending', 'Tasdiqlash kutmoqda'),
        ('approved', 'Tasdiqlangan'),
        ('rejected', 'Rad etilgan')
    )

    REGION_CHOICES = (
        ('tashkent_sh', 'Toshkent shahri'),
        ('tashkent_v', 'Toshkent viloyati'),
        ('fergana', 'Farg\'ona viloyati'),
        ('andijan', 'Andijon viloyati'),
        ('namangan', 'Namangan viloyati'),
        ('samarqand', 'Samarqand viloyati'),
    )
    role = models.CharField(max_length=20,choices=ROLE_CHOICES,default="operator",verbose_name="Foydalanuvchi roli")
    approval_status = models.CharField(max_length=20,choices=APPROVAL_CHOICES,default="pending",verbose_name="tasdiqlash holati")
    phone_number = models.CharField(max_length=15,unique=True,null=True,blank=True,verbose_name="Telefon raqami")
    avatar = models.ImageField(upload_to='avatar/',null=True,blank=True,verbose_name="Avatar (Rasm)")
    main_balance = models.DecimalField(max_digits=12,decimal_places=2,default=0,verbose_name="Asosiy balans")
    paid_amount = models.DecimalField(max_digits=12,decimal_places=2,default=0,verbose_name="To'lab berilgan")
    region = models.CharField(max_length=20,choices=REGION_CHOICES,null=True,blank=True,verbose_name="Viloyat")
    delivery_fee = models.DecimalField(max_digits=10,decimal_places=2,default=0,verbose_name="yetkazish puli")

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

    class Meta:
        verbose_name = "Foydalanuvchi"
        verbose_name_plural = "Foydalanuvchilar"

    def save(self,*args,**kwargs):
        if self.is_superuser or self.role == 'admin':
            self.approval_status = 'approved'
            self.role = "admin"
            self.is_active = True
            self.is_staff = True
        super().save(*args,**kwargs)

class PaymentRequest(models.Model):
    STATUS_CHOICES = (
        ('pending','Kutilmoqda'),
        ('paid','To\'landi'),
        ('rejected','Rad etildi'),

    )

    user = models.ForeignKey(User,on_delete=models.CASCADE,related_name="payment_request",verbose_name='Foydalanuvchi')
    status = models.CharField(max_length=30,choices=STATUS_CHOICES,default='pending',verbose_name='status')
    card_number = models.CharField(max_length=20,verbose_name="Karta raqami (16 xonalik)")
    card_holder = models.CharField(max_length=100,blank=True,null=True,verbose_name="Karta egasi (F.I.SH)")
    amount = models.DecimalField(max_digits=12,decimal_places=3,choices=STATUS_CHOICES,default='pending',verbose_name='Holati')
    admin_comment = models.TextField(blank=True,null=True,verbose_name="Admin izohi / chek")
    created_at = models.DateTimeField(auto_now_add=True,verbose_name="Yatatilgan vaqt")
    updated_at = models.DateTimeField(auto_now=True,verbose_name="Yangilangan vaqt")

    def __str__(self):
        return f"{self.user.username} - {self.amount} - ({self.get_status_display()})"

    class Meta:
        verbose_name = "To'lov so'rovi"
        verbose_name_plural = "to'lov so'rovlari"




