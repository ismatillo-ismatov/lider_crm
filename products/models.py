from django.db import models
from django.contrib.auth import get_user_model
User = get_user_model()

class Category(models.Model):
    name_uz = models.CharField(max_length=255,verbose_name="Nomi (O'zbek tilida)")
    name_ru = models.CharField(max_length=255,null=True,blank=True,verbose_name="Nomi (Rus tilida)")
    name_en = models.CharField(max_length=255,null=True,blank=True,verbose_name="Nomi (Ingliz tilida)")
    image = models.ImageField(upload_to='categories/',null=True,blank=True,verbose_name="Rasm")

    def __str__(self):
        return self.name_uz

    class Meta:
        verbose_name = "Kategoriya"
        verbose_name_plural = "Kategoriyalar"


class Product(models.Model):
    category = models.ForeignKey(Category,on_delete=models.CASCADE,related_name='products',verbose_name='Kategoriya')
    name_uz = models.CharField(max_length=255,verbose_name="Nomi (ozbek tilida)")
    description = models.TextField(verbose_name="Batafsil ma'lumot",null=True,blank=True)
    image = models.ImageField(upload_to='products/',null=True,blank=True,verbose_name='Rasm')
    sku = models.CharField(max_length=100,unique=True,null=True,blank=True)
    price = models.DecimalField(max_digits=12,decimal_places=2,default=0,verbose_name="Asosiy narx")
    edvirtiser_share = models.DecimalField(max_digits=12,decimal_places=2,default=0,verbose_name="Reklamachi ulushi")
    is_active = models.BooleanField(default=True,verbose_name="Sotuvdami?")

    def __str__(self):
        return self.name_uz

    class Meta:
        verbose_name = "mahsulot"
        verbose_name_plural = "mahsulotlar"


class ProductImage(models.Model):
    product = models.ForeignKey(Product,on_delete=models.CASCADE,related_name='images',verbose_name="Mahsolot")
    image = models.ImageField(upload_to='product/gallery/',verbose_name='Qoshimcha rasm')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Mahsulot rasmi"
        verbose_name_plural = "Mahsulot rasmlari"

class Stream(models.Model):
    name = models.CharField(max_length=255,verbose_name="Oqim Nomi")
    product = models.ForeignKey(Product,on_delete=models.CASCADE,related_name='streams',verbose_name="Mahsulotlar")
    user = models.ForeignKey(User,on_delete=models.CASCADE,null=True,blank=True,related_name='streams',verbose_name='Reklamachi')
    views = models.PositiveIntegerField(default=0, verbose_name="ko'rishlar soni")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.product.name_uz}"

    class Meta:
        verbose_name = "oqim"
        verbose_name_plural  = "oqimlar"


