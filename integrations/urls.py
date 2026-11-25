from django.urls import path,include
from integrations.views import basemarket_sync_stock



urlpatterns = [
    path("api/integrations/basemarket/sync-stock/", basemarket_sync_stock, name="basemarket-sync-stock"),

    ]
