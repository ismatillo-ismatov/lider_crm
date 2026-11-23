from django.contrib import admin
from .models import Order,OrderStatusHistory,SystemSettings
# Register your models here.

admin.site.register(Order)
admin.site.register(OrderStatusHistory)
admin.site.register(SystemSettings)