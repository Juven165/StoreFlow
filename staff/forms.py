from django import forms
from staff.models import Product, ProductTransaction


class AddProductForm(forms.ModelForm):

    class Meta:
        model = Product

        fields = (
            'category',
            'name',
            'sku',
            'description',
            'price',
            'cost_price',
            'stock_quantity',
            'image',
            'reorder_level',
        )

        widgets = {
            'category': forms.Select(attrs={
                'class': 'form-select',
            }),

            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter product name',
            }),

            'sku': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. SKU-P001',
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Optional description',
                'rows': 3,
            }),

            'price': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Selling price',
                'min': 0,
                'step': '0.01',
            }),

            'cost_price': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Cost price',
                'min': 0,
                'step': '0.01',
            }),

            'stock_quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
            }),

            'image': forms.ClearableFileInput(attrs={
                'class': 'form-control',
            }),

            'reorder_level': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
            }),
        }

class StockInForm(forms.ModelForm):
    class Meta:
        model = ProductTransaction
        fields = ['product', 'unit_price', 'reference_number', 'notes']
