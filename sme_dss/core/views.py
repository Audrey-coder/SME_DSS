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

from django.db.models import Sum

from django.db.models import Sum
from .models import Sales, Expense, Inventory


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

    context = {

        'total_revenue': total_revenue,

        'total_expenses': total_expenses,

        'net_profit': net_profit,

        'total_inventory': total_inventory # type: ignore

    }

    return render(
        request,
        'analytics.html',
        context
    )
