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
            'current_stock',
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

            'current_stock': forms.NumberInput(attrs={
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

        fields = [
            'product',
            'quantity',
            'unit_price',
            'reference_number',
            'notes',
        ]

        widgets = {
            'product': forms.Select(attrs={
                'class': 'form-select',
            }),

            'quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1,
                'placeholder': 'Enter quantity',
            }),

            'unit_price': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
                'step': '0.01',
                'placeholder': 'Enter unit price',
            }),

            'reference_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Batch / Lot / PO Number',
            }),

            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter optional notes...',
            }),
        }


class StockOutForm(forms.ModelForm):

    class Meta:
        model = ProductTransaction
        fields = ['product', 'quantity', 'notes']

        widgets = {
            'product': forms.Select(attrs={
                'class': 'form-select',
                'id': 'product-select',
            }),

            'quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1,
                'placeholder': 'Enter quantity',
            }),

            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Reason for stock out (e.g. Order #123, Damaged)',
            }),
        }

    def clean_quantity(self):
        quantity = self.cleaned_data.get('quantity')

        if quantity is not None and quantity <= 0:
            raise forms.ValidationError(
                "Quantity must be greater than zero."
            )

        return quantity


class AdjustmentForm(forms.ModelForm):

    class Meta:
        model = ProductTransaction

        fields = [
            'product',
            'adjustment_type',
            'quantity',
            'notes',
        ]

        widgets = {
            'product': forms.Select(attrs={
                'class': 'form-select',
            }),

            'adjustment_type': forms.Select(attrs={
                'class': 'form-select',
            }),

            'quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1,
                'placeholder': 'Enter adjustment quantity',
            }),

            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Explain the reason for this adjustment...',
            }),
        }

    def clean_quantity(self):
        quantity = self.cleaned_data.get('quantity')

        if quantity is not None and quantity <= 0:
            raise forms.ValidationError(
                "Adjustment quantity must be greater than zero."
            )

        return quantity

    def clean_notes(self):
        notes = self.cleaned_data.get('notes')

        if not notes or not notes.strip():
            raise forms.ValidationError(
                "Please provide a reason for the adjustment."
            )

        return notes

