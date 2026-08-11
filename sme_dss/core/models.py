from django.db import models

class Inventory(models.Model):
    item_name = models.CharField(max_length=100)
    quantity = models.IntegerField()
    reorder_level = models.IntegerField()

class Sales(models.Model):
    product_name = models.CharField(max_length=100)
    quantity = models.IntegerField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    sale_date = models.DateField()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=[
                    "product_name",
                    "quantity",
                    "amount",
                    "sale_date",
                ],
                name="unique_sale",
            )]
            
            

class Expense(models.Model):
    category = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    expense_date = models.DateField()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=[
                    "category",
                    "amount",
                    "expense_date",
                ],
                name="unique_expense",
            )]


class Alert(models.Model):
    alert_type = models.CharField(max_length=100)
    message = models.TextField()
    date_created = models.DateTimeField(auto_now_add=True)
