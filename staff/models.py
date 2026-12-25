from django.db import models
from django.conf import settings

class Category(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.PROTECT)
    name = models.CharField(max_length=200)
    sku = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    cost_price = models.DecimalField(max_digits=10, decimal_places=2)

    current_stock = models.PositiveIntegerField(default=0)

    image = models.ImageField(upload_to='products', blank=True)
    reorder_level = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class ProductTransaction(models.Model):

    TRANSACTION_CHOICES = [
        ("Stock In", "Stock In"),
        ("Stock Out", "Stock Out"),
        ("Adjustment", "Adjustment"),
    ]

    ADJUSTMENT_INCREASE = "Increase"
    ADJUSTMENT_DECREASE = "Decrease"

    ADJUSTMENT_CHOICES = [
        (ADJUSTMENT_INCREASE, "Increase"),
        (ADJUSTMENT_DECREASE, "Decrease"),
    ]

    staff = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='product_transactions'
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT
    )

    transaction_type = models.CharField(
        max_length=200,
        choices=TRANSACTION_CHOICES
    )

    adjustment_type = models.CharField(
        max_length=50,
        choices=ADJUSTMENT_CHOICES,
        blank=True,
        null=True,
        help_text="Specify whether stock is increased or decreased."
    )

    quantity = models.PositiveIntegerField(default=0)

    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    reference_number = models.CharField(
        max_length=200,
        blank=True
    )

    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.transaction_type


class Customer(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"