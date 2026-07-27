from django import forms
from .models import Sales, Expense, Inventory


class SalesForm(forms.ModelForm):
    class Meta:
        model = Sales
        fields = '__all__'

        widgets = {
            'product_name': forms.TextInput(
                attrs={'class': 'form-control'}
            ),
            'quantity': forms.NumberInput(
                attrs={'class': 'form-control'}
            ),
            'amount': forms.NumberInput(
                attrs={'class': 'form-control'}
            ),
            'sale_date': forms.DateInput(
                attrs={
                    'class': 'form-control',
                    'type': 'date'
                }
            )
        }


class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = '__all__'

        widgets = {
            'category': forms.TextInput(
                attrs={'class': 'form-control'}
            ),
            'amount': forms.NumberInput(
                attrs={'class': 'form-control'}
            ),
            'expense_date': forms.DateInput(
                attrs={
                    'class': 'form-control',
                    'type': 'date'
                }
            )
        }


class InventoryForm(forms.ModelForm):
    class Meta:
        model = Inventory
        fields = '__all__'

        widgets = {
            'item_name': forms.TextInput(
                attrs={'class': 'form-control'}
            ),
            'quantity': forms.NumberInput(
                attrs={'class': 'form-control'}
            ),
            'reorder_level': forms.NumberInput(
                attrs={'class': 'form-control'}
            )
        }

class UploadFileForm(forms.Form):
    file = forms.FileField(
        label="Select CSV or Excel File"
    )