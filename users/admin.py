from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username','role')
    fieldsets = UserAdmin.fieldsets + (
        ("Qo'shimcha", {'fields': ('role',)}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Qo'shimcha", {'fields': ('role',)}),
    )
