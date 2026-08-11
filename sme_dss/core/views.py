from django.shortcuts import render, redirect

from .models import (
    Sales,
    Expense,
    Inventory
)

from .forms import (
    SalesForm,
    ExpenseForm,
    InventoryForm,
    UploadFileForm
)

from django.db.models import Sum, F, Count, Avg
from django.db.models.functions import TruncMonth
from django.db import models
from django.contrib import messages
from django.shortcuts import redirect
from .models import Sales, Expense, Inventory
from decimal import Decimal
from datetime import date
from django.contrib.auth.decorators import login_required
import json
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from django.http import HttpResponse, request
from .forms import UploadFileForm
from .helpers import read_uploaded_file
from .helpers import import_dataframe
from django.core.paginator import Paginator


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

    sales_list = Sales.objects.all().order_by("-sale_date", "-id")

    paginator = Paginator(sales_list, 50)

    page_number = request.GET.get("page")

    sales = paginator.get_page(page_number)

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
def upload_sales(request):

    if request.method == "POST":
        form = UploadFileForm(request.POST, request.FILES)

        if form.is_valid():
            df = read_uploaded_file(request.FILES["file"])

            field_mapping = {
                "Product": "product_name",
                "Qty": "quantity",
                "Amount": "amount",
                "Date": "sale_date",
            }

            imported = import_dataframe(df, Sales, field_mapping)

            messages.success(request, f"Successfully imported {imported} sales records.")

    return redirect("sales")


@login_required
def expense_list(request):

    expenses_list = Expense.objects.all().order_by("-expense_date", "-id")

    paginator = Paginator(expenses_list, 50)

    page_number = request.GET.get("page")

    expenses = paginator.get_page(page_number)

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

def upload_expenses(request):

    if request.method == "POST":
        form = UploadFileForm(request.POST, request.FILES)

        if form.is_valid():

            df = read_uploaded_file(request.FILES["file"])

            field_mapping = {
                "Category": "category",
                "Amount": "amount",
                "Date": "expense_date",
            }

            imported =import_dataframe(df, Expense, field_mapping)

            messages.success(request, f"Successfully imported {imported} expense records.")

    return redirect("expenses")

@login_required
def inventory_list(request):

    inventory_list = Inventory.objects.all().order_by("-id")

    paginator = Paginator(inventory_list, 50)

    page_number = request.GET.get("page")

    inventory_items = paginator.get_page(page_number)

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
            'inventory_items': inventory_items,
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

def upload_inventory(request):
    if request.method == "POST":
        form = UploadFileForm(request.POST, request.FILES)

        if form.is_valid():
            df = read_uploaded_file(request.FILES["file"])

            field_mapping = {
                "Item": "item_name",
                "Qty": "quantity",
                "Reorder Level": "reorder_level",
            }

            imported = import_dataframe(df, Inventory, field_mapping)
            messages.success(request, f"Successfully imported {imported} inventory records.")

    return redirect("inventory")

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

    # ==============================
    # BUSINESS HEALTH SCORE
    # ==============================

    health_score = 100

    # Expense ratio
    expense_ratio = 0

    if total_revenue > 0:
        expense_ratio = float(total_expenses / total_revenue)

    if expense_ratio > 0.80:
        health_score -= 25
    elif expense_ratio > 0.60:
        health_score -= 10

    # Negative profit
    if net_profit < 0:
        health_score -= 30

    low_stock = Inventory.objects.filter(
        quantity__lte=F('reorder_level')
    )

    # Low stock penalty
    health_score -= min(low_stock.count() * 2, 20)

    health_score = max(0, health_score)

    if health_score >= 90:
        health_status = "Excellent"

    elif health_score >= 75:
        health_status = "Good"

    elif health_score >= 60:
        health_status = "Fair"

    else:
        health_status = "Needs Attention"

    decision_summary = []

    if net_profit < 0:
        decision_summary.append(
            "Business is operating at a loss. Reduce operating expenses."
        )

    if expense_ratio > 0.80:
        decision_summary.append(
            "Expenses are consuming over 80% of revenue."
    )

    if low_stock.exists():
        decision_summary.append(
            f"{low_stock.count()} inventory items require restocking."
    )

    if total_revenue > total_expenses:
        decision_summary.append(
            "Business remains profitable."
        )

    if not decision_summary:
        decision_summary.append(
            "Business is performing well. Continue monitoring operations."
        )
    
    recommendations = []

    if expense_ratio > 0.80:
        recommendations.append(
            "Reduce unnecessary operating expenses."
    )

    if net_profit < 0:
        recommendations.append(
            "Review pricing strategy to improve profitability."
    )

    if low_stock.exists():
        recommendations.append(
            "Reorder inventory items below their reorder level."
    )

    if total_revenue > total_expenses:
        recommendations.append(
            "Maintain current financial strategy while monitoring growth."
    )

    if health_score >= 90:
        recommendations.append(
            "Consider expanding inventory or entering new markets."
    )
        
    top_products = (
        Sales.objects
        .values("product_name")
        .annotate(total_sold=Sum("quantity"))
        .order_by("-total_sold")[:5]
    )

    average_sale = Sales.objects.aggregate(
        avg=Avg("amount")
    )["avg"] or 0

    highest_sale = Sales.objects.order_by("-amount").first()
    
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

        "health_score": health_score,

        "health_status": health_status,

        "decision_summary": decision_summary,

        "recommendations": recommendations,

        "top_products": top_products,

        "average_sale": average_sale,
        
        "highest_sale": highest_sale,

        "recommendations": recommendations,

        "forecast_revenue": forecast_revenue,

        "forecast_profit": forecast_profit,

        'sales_labels': json.dumps(sales_labels),
        'sales_values': json.dumps(sales_values),

        'expense_values': json.dumps(expense_values),
        'expense_labels': json.dumps(expense_labels),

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

    total_sales = Sales.objects.aggregate(
        total=Sum("amount")
    )["total"] or 0

    total_expenses = Expense.objects.aggregate(
        total=Sum("amount")
    )["total"] or 0

    total_inventory = Inventory.objects.aggregate(
        total=Sum("quantity")
    )["total"] or 0

    total_products = Inventory.objects.count()

    profit = total_sales - total_expenses
    
    if profit > 0:
        health = "Healthy"
        health_class = "success"
    elif profit == 0:
        health = "Break-even"
        health_class = "warning"
    else:
        health = "Needs Attention"
        health_class = "danger"

    recommendations = []

    if profit < 0:
        recommendations.append(
            "Reduce business expenses to improve profitability."
        )

    if Inventory.objects.filter(
            quantity__lte=F("reorder_level")
        ).exists():

        recommendations.append(
            "Restock low inventory items."
        )
    if total_sales == 0:

        recommendations.append(
            "Increase sales through promotions and marketing."
        )

    if not recommendations:

        recommendations.append(
            "Business performance is satisfactory. Continue monitoring operations."
        )

    low_stock = Inventory.objects.filter(
        quantity__lte=F("reorder_level")
    )

    # Get all records
    sales_list = Sales.objects.all().order_by("-sale_date","-id")
    expenses_list = Expense.objects.all().order_by("-expense_date","-id")
    inventory_list = Inventory.objects.all().order_by("-id")

    # Create paginators (50 records per page)
    sales_paginator = Paginator(sales_list, 50)
    expenses_paginator = Paginator(expenses_list, 50)
    inventory_paginator = Paginator(inventory_list, 50)

    # Get current page numbers
    sales_page = request.GET.get("sales_page")
    expense_page = request.GET.get("expense_page")
    inventory_page = request.GET.get("inventory_page")

    # Get paginated objects
    sales = sales_paginator.get_page(sales_page)
    expenses = expenses_paginator.get_page(expense_page)
    inventory_items = inventory_paginator.get_page(inventory_page)

    context = {

        "today": date.today(),

        "total_sales": total_sales,

        "total_expenses": total_expenses,

        "profit": profit,

        "health": health,

        "health_class": health_class,

        "recommendations": recommendations,

        "inventory": total_inventory,

        "products": total_products,

        "low_stock": low_stock,

        "sales": sales,

        "expenses": expenses,

        "inventory_items": inventory_items,

    }

    return render(
        request,
        "reports.html",
        context
    )

def add_page_footer(canvas, doc):

    canvas.saveState()

    canvas.setFont("Helvetica", 9)

    canvas.drawString(
        inch,
        0.5 * inch,
        f"Generated on: {date.today():%d %B %Y}"
    )

    canvas.drawRightString(
        7.5 * inch,
        0.5 * inch,
        f"Page {doc.page}"
    )

    canvas.restoreState()

@login_required
def generate_pdf(request):

    response = HttpResponse(content_type='application/pdf')

    response['Content-Disposition'] = 'attachment; filename="SME_Report.pdf"'

    doc = SimpleDocTemplate(response, pagesize=letter)

    styles = getSampleStyleSheet()

    elements = []

    elements.append(Paragraph("<b>SME Decision Support System</b>", styles['Title']))
    elements.append(Paragraph("Business Performance Report", styles['Heading2']))
    elements.append(Spacer(1, 20))

    total_sales = Sales.objects.aggregate(Sum("amount"))["amount__sum"] or 0
    total_expenses = Expense.objects.aggregate(Sum("amount"))["amount__sum"] or 0
    profit = total_sales - total_expenses

    if profit > 0:
        health = "Healthy"
    elif profit == 0:
        health = "Break-even"
    else:
        health = "Needs Attention"

    summary = [

        ["Metric", "Value"],

        ["Total Sales", f"KES {total_sales}"],

        ["Total Expenses", f"KES {total_expenses}"],

        ["Net Profit", f"KES {profit}"],

        ["Business Health",health]

    ]

    table = Table(summary)

    table.setStyle(TableStyle([

        ("BACKGROUND", (0,0), (-1,0), colors.darkblue),

        ("TEXTCOLOR", (0,0), (-1,0), colors.white),

        ("GRID", (0,0), (-1,-1), 1, colors.black),

        ("BACKGROUND", (0,1), (-1,-1), colors.beige),

        ("ALIGN", (0,0), (-1,-1), "CENTER"),

        ("BOTTOMPADDING", (0,0), (-1,0), 12),

    ]))

    elements.append(table)

    elements.append(Spacer(1,20))

    elements.append(Paragraph("<b>Sales Records</b>", styles['Heading2']))

    sales_data = [

        ["Product", "Qty", "Amount", "Date"]

    ]

    for sale in Sales.objects.all():

        sales_data.append([

            sale.product_name,

            str(sale.quantity),

            f"KES {sale.amount}",

            str(sale.sale_date)

        ])

    sales_table = Table(sales_data)

    sales_table.setStyle(TableStyle([

        ("GRID",(0,0),(-1,-1),1,colors.grey),

        ("BACKGROUND",(0,0),(-1,0),colors.lightblue),

        ("ALIGN",(0,0),(-1,-1),"CENTER")

    ]))

    elements.append(sales_table)

    elements.append(Paragraph("<b>Expense Records</b>", styles["Heading2"]))

    expense_data = [
        ["Category", "Amount", "Date"]
    ]

    for expense in Expense.objects.all():

        expense_data.append([
            expense.category,
            f"KES {expense.amount}",
            str(expense.expense_date)
        ])

    expense_table = Table(expense_data)

    expense_table.setStyle(TableStyle([
        ("GRID", (0,0), (-1,-1), 1, colors.grey),
        ("BACKGROUND", (0,0), (-1,0), colors.lightcoral),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("ALIGN", (0,0), (-1,-1), "CENTER")
    ]))

    elements.append(expense_table)
    elements.append(Spacer(1,20))

    elements.append(Paragraph("<b>Inventory Report</b>", styles["Heading2"]))

    inventory_data = [
        ["Item", "Quantity", "Reorder Level"]
    ]

    for item in Inventory.objects.all():

        inventory_data.append([
            item.item_name,
            str(item.quantity),
            str(item.reorder_level)
        ])

    inventory_table = Table(inventory_data)

    inventory_table.setStyle(TableStyle([ 
        ("GRID", (0,0), (-1,-1), 1, colors.grey),
        ("BACKGROUND", (0,0), (-1,0), colors.darkgreen),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("ALIGN", (0,0), (-1,-1), "CENTER")
    ]))

    elements.append(inventory_table)
    elements.append(Spacer(1,20))

    elements.append(
        Paragraph(
            "<b>Business Recommendations</b>",
            styles["Heading2"]
        )
    )
    
    recommendations = []

    if profit < 0:

        recommendations.append(
            "• Reduce operating expenses."
        )

    if Inventory.objects.filter(
            quantity__lte=F("reorder_level")
        ).exists():

        recommendations.append(
            "• Restock low inventory items."
        )


    if total_sales == 0:

        recommendations.append(
            "• Improve sales through marketing."
        )

    if not recommendations:

        recommendations.append(
            "• Business is performing well."
        )

    for rec in recommendations:

        elements.append(
            Paragraph(rec, styles["BodyText"])
       )

    elements.append(Paragraph("<b>Low Stock Items</b>", styles["Heading2"]))

    low_stock_data = [
        ["Item", "Quantity", "Reorder Level"]
    ]

    for item in Inventory.objects.filter(quantity__lte=F("reorder_level")):

        low_stock_data.append([
            item.item_name,
            str(item.quantity),
            str(item.reorder_level)
        ])

    if len(low_stock_data) == 1:
        low_stock_data.append([
            "No low stock items",
            "-",
            "-"
        ])

    low_stock_table = Table(low_stock_data)

    low_stock_table.setStyle(TableStyle([
        ("GRID", (0,0), (-1,-1), 1, colors.grey),
        ("BACKGROUND", (0,0), (-1,0), colors.orange),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("ALIGN", (0,0), (-1,-1), "CENTER")
    ]))

    elements.append(low_stock_table)

    doc.build(
        elements,
        onFirstPage=add_page_footer,
        onLaterPages=add_page_footer
    )

    return response