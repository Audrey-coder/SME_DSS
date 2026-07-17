from django.contrib import admin

from .models import Sales, Expense, Inventory, Alert

admin.site.register(Sales)
admin.site.register(Expense)
admin.site.register(Inventory)
admin.site.register(Alert)
