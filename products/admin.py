from django.contrib import admin
from .models import Category,Product,Stream
# Register your models here.

admin.site.register(Category)
admin.site.register(Product)
@admin.register(Stream)
class StreamAdmin(admin.ModelAdmin):
    list_display = ['id','name','product','user','get_edvirtiser_share','views','created_at']
    readonly_fields = ['get_edvirtiser_share']

    def get_edvirtiser_share(self,obj):
        if obj.product:
            return f"{obj.product.edvirtiser_share:,} so'm"

    get_edvirtiser_share.short_description = "Targetolig ulushi ( edvirtiser_share )"

