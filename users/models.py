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

    REGION_CHOICES = (
        ('tashkent_sh', 'Toshkent shahri'),
        ('tashkent_v', 'Toshkent viloyati'),
        ('fergana', 'Farg\'ona viloyati'),
        ('andijan', 'Andijon viloyati'),
        ('namangan', 'Namangan viloyati'),
        ('samarqand', 'Samarqand viloyati'),
    )
    role = models.CharField(max_length=20,choices=ROLE_CHOICES,default="operator",verbose_name="Foydalanuvchi roli")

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