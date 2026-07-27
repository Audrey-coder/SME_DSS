from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [

    path(
        '',
        auth_views.LoginView.as_view(
            template_name='login.html'
       ),
       name='login'
    ),

    path(
        'logout/',
        auth_views.LogoutView.as_view(),
        name='logout'
    ),

    path(
        'dashboard/',
        views.dashboard,
        name='dashboard'
    ),

    path(
        'sales/',
        views.sales_list,
        name='sales'
    ),

    path(
        'expenses/',
        views.expense_list,
        name='expenses'
    ),

    path(
        'inventory/',
        views.inventory_list,
        name='inventory'
    ),

    path(
    'expenses/update/<int:id>/',
    views.update_expense,
    name='update_expense'
    ),

path(
    'expenses/delete/<int:id>/',
    views.delete_expense,
    name='delete_expense'
),

path(
    'inventory/update/<int:id>/',
    views.update_inventory,
    name='update_inventory'
),

path(
    'inventory/delete/<int:id>/',
    views.delete_inventory,
    name='delete_inventory'
),

path(
    'sales/update/<int:id>/',
    views.update_sale,
    name='update_sale'
),

path(
    'sales/delete/<int:id>/',
    views.delete_sale,
    name='delete_sale'
),

path(
    'analytics/',
    views.analytics,
    name='analytics'
),

path(
    "reports/",
    views.reports,
    name="reports"
),

path(
    "generate-pdf/",
    views.generate_pdf,
    name="generate_pdf"
),

path("sales/upload/", 
     views.upload_sales, 
     name="upload_sales"),

path("expenses/upload/", 
     views.upload_expenses, 
     name="upload_expenses"),

path("inventory/upload/", 
     views.upload_inventory, 
     name="upload_inventory"),

]