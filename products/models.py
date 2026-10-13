from django.db import models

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
    image = models.ImageField(upload_to='products/',null=True,blank=True,verbose_name='Rasm')
    price = models.DecimalField(max_digits=12,decimal_places=2,default=0,verbose_name="Asosiy narx")
    edvirtiser_share = models.DecimalField(max_digits=12,decimal_places=2,default=0,verbose_name="Reklamachi ulushi")
    is_active = models.BooleanField(default=True,verbose_name="Sotuvdami?")

    def __str__(self):
        return self.name_uz

    class Meta:
        verbose_name = "mahsulot"
        verbose_name_plural = "mahsulotlar"
