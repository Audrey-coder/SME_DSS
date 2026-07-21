from django.shortcuts import render, redirect

from .models import (
    Sales,
    Expense,
    Inventory
)

from .forms import (
    SalesForm,
    ExpenseForm,
    InventoryForm
)

from django.db.models import Sum, F
from django.db.models.functions import TruncMonth
from django.db import models
from .models import Sales, Expense, Inventory
from decimal import Decimal
from django.contrib.auth.decorators import login_required
import json

@login_required
def dashboard(request):

    total_revenue = Sales.objects.aggregate(
        total=Sum('amount')
    )['total'] or 0

    total_expenses = Expense.objects.aggregate(
        total=Sum('amount')
    )['total'] or 0

    total_sales = Sales.objects.count()

    total_inventory = Inventory.objects.count()

    net_profit = total_revenue - total_expenses

    context = {
        'total_revenue': total_revenue,
        'total_expenses': total_expenses,
        'total_sales': total_sales,
        'total_inventory': total_inventory,
        'net_profit': net_profit,
    }

    return render(
        request,
        'dashboard.html',
        context
    )

@login_required
def sales_list(request):

    sales = Sales.objects.all()

    if request.method == 'POST':

        form = SalesForm(request.POST)

        if form.is_valid():

            form.save()

            return redirect('sales')

    else:

        form = SalesForm()

    return render(
        request,
        'sales.html',
        {
            'sales': sales,
            'form': form
        }
    )

def update_sale(request, id):

    sale = Sales.objects.get(id=id)

    if request.method == 'POST':

        form = SalesForm(
            request.POST,
            instance=sale
        )

        if form.is_valid():
            form.save()
            return redirect('sales')

    else:

        form = SalesForm(
            instance=sale
        )

    return render(
        request,
        'sales.html',
        {
            'sales': Sales.objects.all(),
            'form': form,
            'editing': True
        }
    )

def delete_sale(request, id):

    sale = Sales.objects.get(id=id)

    sale.delete()

    return redirect('sales')


@login_required
def expense_list(request):

    expenses = Expense.objects.all()

    if request.method == 'POST':

        form = ExpenseForm(request.POST)

        if form.is_valid():

            form.save()

            return redirect('expenses')

    else:

        form = ExpenseForm()

    return render(
        request,
        'expenses.html',
        {
            'expenses': expenses,
            'form': form
        }
    )

def update_expense(request, id):

    expense = Expense.objects.get(id=id)

    if request.method == 'POST':

        form = ExpenseForm(
            request.POST,
            instance=expense
        )

        if form.is_valid():
            form.save()
            return redirect('expenses')

    else:

        form = ExpenseForm(
            instance=expense
        )

    return render(
        request,
        'expenses.html',
        {
            'expenses': Expense.objects.all(),
            'form': form,
            'editing': True
        }
    )

def delete_expense(request, id):

    expense = Expense.objects.get(id=id)

    expense.delete()

    return redirect('expenses')

@login_required
def inventory_list(request):

    inventory = Inventory.objects.all()

    if request.method == 'POST':

        form = InventoryForm(request.POST)

        if form.is_valid():

            form.save()

            return redirect('inventory')

    else:

        form = InventoryForm()

    return render(
        request,
        'inventory.html',
        {
            'inventory': inventory,
            'form': form
        }
    )

def update_inventory(request, id):

    inventory = Inventory.objects.get(id=id)

    if request.method == 'POST':

        form = InventoryForm(
            request.POST,
            instance=inventory
        )

        if form.is_valid():
            form.save()
            return redirect('inventory')

    else:

        form = InventoryForm(
            instance=inventory
        )

    return render(
        request,
        'inventory.html',
        {
            'inventory': Inventory.objects.all(),
            'form': form,
            'editing': True
        }
    )

def delete_inventory(request, id):

    item = Inventory.objects.get(id=id)

    item.delete()

    return redirect('inventory')

@login_required
def analytics(request):

    total_revenue = (
        Sales.objects.aggregate(
            Sum('amount')
        )['amount__sum']
        or 0
    )

    total_expenses = (
        Expense.objects.aggregate(
            Sum('amount')
        )['amount__sum']
        or 0
    )

    net_profit = (
        total_revenue -
        total_expenses
    )

    total_inventory = Inventory.objects.count()

    health_score = 100

    if net_profit < 0:
        health_score -= 40

    if total_revenue > 0 and total_expenses > (Decimal('0.8') * total_revenue):
        health_score -= 20

    low_stock = Inventory.objects.filter(
        quantity__lte=F('reorder_level')
    )

    if low_stock.exists():
        health_score -= 20

    if health_score < 0:
        health_score = 0
    
    alerts = []

    if net_profit < 0:
        alerts.append(
            "Business is operating at a loss."
        )

    if total_revenue > 0 and total_expenses > (Decimal('0.80') * total_revenue):
        alerts.append(
            "Expenses exceed 80% of revenue."
        )

    for item in low_stock:
        alerts.append(
            f"{item.item_name} is below the reorder level."
        )
    
    recommendations = []

    if net_profit < 0:

        recommendations.append(
            "Reduce operational expenses."
        )

    if low_stock.exists():

        recommendations.append(
            "Restock low inventory items."
        )

    if total_revenue == 0:

        recommendations.append(
            "Record sales to begin generating analytics."
        )

    if not recommendations:

        recommendations.append(
            "Business performance is satisfactory."
        )
    
    forecast_revenue = round(
        total_revenue * Decimal('1.10'),
        2
    )

    forecast_profit = forecast_revenue - total_expenses

    monthly_sales = (
        Sales.objects
        .annotate(month=TruncMonth('sale_date'))
        .values('month')
        .annotate(total=Sum('amount'))
        .order_by('month')
    )

    monthly_expenses = (
        Expense.objects
        .annotate(month=TruncMonth('expense_date'))
        .values('month')
        .annotate(total=Sum('amount'))
        .order_by('month')
    )

    inventory = Inventory.objects.all()

    sales_labels = []
    sales_values = []

    for sale in monthly_sales:

        sales_labels.append(
            sale['month'].strftime('%b %Y')
        )

        sales_values.append(
            float(sale['total'])
        )

    expense_labels = []
    expense_values = []

    for expense in monthly_expenses:

        expense_labels.append(
            expense['month'].strftime('%b %Y')
        )

        expense_values.append(
            float(expense['total'])
        ) 

    inventory_labels = []
    inventory_values = []

    for item in inventory:

        inventory_labels.append(
            item.item_name
        )

        inventory_values.append(
            item.quantity
        )

    context = {

        'total_revenue': total_revenue,

        'total_expenses': total_expenses,

        'net_profit': net_profit,

        'total_inventory': total_inventory,
        
        "health_score": health_score,

        "alerts": alerts,

        "recommendations": recommendations,

        "forecast_revenue": forecast_revenue,

        "forecast_profit": forecast_profit,

        'sales_labels': json.dumps(sales_labels),
        'sales_values': json.dumps(sales_values),

        'expense_labels': json.dumps(expense_labels),
        'expense_values': json.dumps(expense_values),

        'inventory_labels': json.dumps(inventory_labels),
        'inventory_values': json.dumps(inventory_values),

    }

    return render(
        request,
        'analytics.html',
        context
    )

@login_required
def reports(request):
    return render(request, "reports.html")