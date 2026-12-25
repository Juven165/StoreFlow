from django.http import JsonResponse
from datetime import timedelta
from django.db.models.functions import TruncDate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count
from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Sum, Q, F
from decimal import Decimal
from django.utils import timezone
from django.views.decorators.http import require_POST
from .forms import AddProductForm, StockInForm, StockOutForm, AdjustmentForm
from django.db import transaction as db_transaction
from .models import Product, ProductTransaction, Customer, Category

@login_required
def staff_dashboard(request):
    products = Product.objects.all()
    product_transactions = ProductTransaction.objects.all()
    timeframe = request.GET.get('timeframe', '').strip
    today = timezone.now().date()
    
    if timeframe == "30":
        start_date = today - timedelta(days=29)
    
    elif timeframe == "all":
        start_date = None
        
    else:
        start_date = today - timedelta(days=6)

    total_sales = product_transactions.aggregate(
        total=Sum('total_amount')
    )['total'] or 0

    total_transactions = product_transactions.count()

    total_products = products.count()

    total_customer = Customer.objects.count()
    
    recent_transactions = (
        ProductTransaction.objects
        .select_related('product')
        .order_by('-created_at')[:10]
    )

    context = {
        'products': products,
        'product_transactions': product_transactions,
        'total_sales': total_sales,
        'total_transactions': total_transactions,
        'total_products': total_products,
        'total_customer': total_customer,
        'recent_transactions': recent_transactions,
    }

    return render(request, 'dashboard/staff_dashboard.html', context)

@login_required
def sales_overtime(request):
    timeframe = request.GET.get("timeframe", "7")
    today = timezone.now().date()

    if timeframe == "30":
        start_date = today - timedelta(days=29)

    elif timeframe == "all":
        first = (
            ProductTransaction.objects
            .order_by("created_at")
            .first()
        )

        if not first:
            return JsonResponse({
                "dates": [],
                "transaction_count": []
            })

        start_date = first.created_at.date()

    else:
        start_date = today - timedelta(days=6)

    transactions = (
        ProductTransaction.objects
        .filter(created_at__date__range=(start_date, today))
        .annotate(date=TruncDate("created_at"))
        .values("date")
        .annotate(total=Count("id"))
        .order_by("date")
    )

    transactions_dict = {
        item["date"]: item["total"]
        for item in transactions
    }

    dates = []
    transaction_count = []

    current_date = start_date

    while current_date <= today:
        dates.append(current_date.strftime("%Y-%m-%d"))
        transaction_count.append(
            transactions_dict.get(current_date, 0)
        )
        current_date += timedelta(days=1)

    return JsonResponse({
        "dates": dates,
        "transaction_count": transaction_count,
    })

@login_required
def sales(request):
    query = request.GET.get('q', '').strip()
    selected_category = request.GET.get('category', '')

    products = Product.objects.filter(
        is_active=True
    ).select_related('category').order_by('-created_at')

    if query:
        products = products.filter(
            Q(name__icontains=query) |
            Q(sku__icontains=query) |
            Q(category__name__icontains=query)
        )

    if selected_category:
        products = products.filter(category_id=selected_category)

    categories = Category.objects.all().order_by('name')

    recent_sales = (
        ProductTransaction.objects
        .select_related('product')
        .order_by('-created_at')[:5]
    )

    # Get cart from session
    cart = request.session.get('storeflow_cart', {})

    cart_items = []
    subtotal = Decimal('0.00')

    for product_id, quantity in cart.items():
        product = Product.objects.filter(
            id=product_id,
            is_active=True
        ).first()

        if product:
            quantity = int(quantity)
            line_total = product.price * quantity

            cart_items.append({
                'id': product.id,
                'name': product.name,
                'price': product.price,
                'quantity': quantity,
                'line_total': line_total,
            })

            subtotal += line_total

    context = {
        'products': products,
        'categories': categories,
        'query': query,
        'selected_category': selected_category,
        'recent_sales': recent_sales,
        'cart_items': cart_items,
        'subtotal': subtotal,
    }

    return render(request, 'staff/sales.html', context)


@require_POST
def update_cart(request):

    cart = request.session.get('storeflow_cart', {})

    action = request.POST.get('action')
    product_id = request.POST.get('product_id')

    if action == 'clear':
        cart = {}

    elif action == 'add':
        product = get_object_or_404(
            Product,
            id=product_id,
            is_active=True
        )

        current_quantity = int(cart.get(str(product.id), 0))

        if current_quantity >= product.current_stock:
            return JsonResponse({
                'success': False,
                'message': 'Not enough stock available.'
            }, status=400)

        cart[str(product.id)] = current_quantity + 1

    elif action in ['increase', 'decrease', 'remove']:

        if product_id not in cart:
            return JsonResponse({
                'success': False,
                'message': 'Product is not in your cart.'
            }, status=404)

        if action == 'remove':
            del cart[product_id]

        else:
            product = get_object_or_404(
                Product,
                id=product_id,
                is_active=True
            )

            quantity = int(cart[product_id])

            if action == 'increase':
                if quantity >= product.current_stock:
                    return JsonResponse({
                        'success': False,
                        'message': 'Not enough stock available.'
                    }, status=400)

                cart[product_id] = quantity + 1

            elif action == 'decrease':
                if quantity <= 1:
                    del cart[product_id]
                else:
                    cart[product_id] = quantity - 1

    else:
        return JsonResponse({
            'success': False,
            'message': 'Invalid cart action.'
        }, status=400)

    request.session['storeflow_cart'] = cart
    request.session.modified = True

    # Recalculate cart
    items = []
    subtotal = Decimal('0.00')

    for pid, quantity in cart.items():

        product = Product.objects.filter(
            id=pid,
            is_active=True
        ).first()

        if not product:
            continue

        quantity = int(quantity)
        line_total = product.price * quantity
        subtotal += line_total

        items.append({
            'id': product.id,
            'name': product.name,
            'price': str(product.price),
            'quantity': quantity,
            'line_total': str(line_total),
        })

    return JsonResponse({
        'success': True,
        'items': items,
        'subtotal': str(subtotal),
        'total': str(subtotal),
    })

@login_required
def inventory(request):

    # Get active products
    products = Product.objects.filter(
        is_active=True
    ).select_related('category').order_by('-created_at')

    # Inventory summary
    total_products = products.count()

    in_stock = products.filter(
        current_stock__gt=F('reorder_level')
    ).count()

    low_stock = products.filter(
        current_stock__gt=0,
        current_stock__lte=F('reorder_level')
    ).count()

    out_of_stock = products.filter(
        current_stock=0
    ).count()

    # Latest stock transactions
    product_trans = (
        ProductTransaction.objects
        .select_related('product')
        .order_by('-created_at')[:5]
    )

    context = {
        'products': products,
        'product_trans': product_trans,
        'total_products': total_products,
        'in_stock': in_stock,
        'low_stock': low_stock,
        'out_of_stock': out_of_stock,
    }

    return render(request, 'staff/inventory.html', context)

@login_required
def add_product(request):

    if request.method == 'POST':
        form = AddProductForm(request.POST, request.FILES)

        if form.is_valid():
            product = form.save()
            messages.success(
                request,
                f"{product.name} added successfully!"
            )
            return redirect('inventory')

    else:
        form = AddProductForm()

    return render(request, 'staff/add_product.html', {
        'form': form
    })

@login_required
def stock_in(request):

    if request.method == "POST":
        form = StockInForm(request.POST)

        if form.is_valid():

            with db_transaction.atomic():

                stock_transaction = form.save(commit=False)

                stock_transaction.transaction_type = "Stock In"
                stock_transaction.staff = request.user
                stock_transaction.total_amount = (
                    stock_transaction.quantity *
                    stock_transaction.unit_price
                )

                product = stock_transaction.product

                product.current_stock += stock_transaction.quantity
                product.save(update_fields=[
                    'current_stock',
                    'updated_at'
                ])

                stock_transaction.stock_quantity = product.current_stock

                if product.current_stock == 0:
                    stock_transaction.stock = "Out of Stock"
                elif product.current_stock <= product.reorder_level:
                    stock_transaction.stock = "Low Stock"
                else:
                    stock_transaction.stock = "In Stock"

                stock_transaction.save()

            messages.success(
                request,
                f"{product.name} stock updated successfully!"
            )

            return redirect('stock_in')

    else:
        form = StockInForm()

    return render(request, 'staff/stock_in.html', {
        'form': form
    })

@login_required
def stock_out(request):

    if request.method == "POST":
        form = StockOutForm(request.POST)

        if form.is_valid():

            with db_transaction.atomic():

                # Lock the product row while updating stock
                product = get_object_or_404(
                    Product.objects.select_for_update(),
                    pk=form.cleaned_data['product'].pk,
                    is_active=True
                )

                quantity = form.cleaned_data['quantity']

                # Check available stock
                if quantity > product.current_stock:
                    form.add_error(
                        'quantity',
                        f"Insufficient stock. Available quantity: {product.current_stock}."
                    )

                else:
                    # Prepare transaction record
                    stock_transaction = form.save(commit=False)

                    stock_transaction.product = product
                    stock_transaction.staff = request.user
                    stock_transaction.transaction_type = "Stock Out"

                    # Use cost price for inventory valuation
                    stock_transaction.unit_price = product.cost_price
                    stock_transaction.total_amount = (
                        product.cost_price * quantity
                    )

                    # No reference number required for this form
                    stock_transaction.reference_number = ""

                    # Deduct stock
                    product.current_stock -= quantity

                    product.save(update_fields=[
                        'current_stock',
                        'updated_at'
                    ])

                    # Save transaction history
                    stock_transaction.save()

                    messages.success(
                        request,
                        f"{quantity} units of {product.name} deducted successfully!"
                    )

                    return redirect('stock_out')

    else:
        form = StockOutForm()

    return render(request, 'staff/stock_out.html', {
        'form': form
    })

@login_required
def adjustment(request):

    if request.method == "POST":
        form = AdjustmentForm(request.POST)

        if form.is_valid():

            with db_transaction.atomic():

                product = get_object_or_404(
                    Product.objects.select_for_update(),
                    pk=form.cleaned_data['product'].pk,
                    is_active=True
                )

                quantity = form.cleaned_data['quantity']
                adjustment_type = form.cleaned_data['adjustment_type']

                if adjustment_type == "Increase":

                    product.current_stock += quantity
                    success_message = (
                        f"{quantity} units added to {product.name} successfully!"
                    )

                elif adjustment_type == "Decrease":

                    if quantity > product.current_stock:
                        form.add_error(
                            'quantity',
                            f"Insufficient stock. Available quantity: "
                            f"{product.current_stock}."
                        )

                    else:
                        product.current_stock -= quantity
                        success_message = (
                            f"{quantity} units deducted from {product.name} successfully!"
                        )

                else:
                    form.add_error(
                        'adjustment_type',
                        "Please select a valid adjustment type."
                    )

                if not form.errors:

                    stock_transaction = form.save(commit=False)

                    stock_transaction.product = product
                    stock_transaction.transaction_type = "Adjustment"
                    stock_transaction.staff = request.user

                    # Inventory valuation
                    stock_transaction.unit_price = product.cost_price
                    stock_transaction.total_amount = (
                        product.cost_price * quantity
                    )

                    product.save(update_fields=[
                        'current_stock',
                        'updated_at'
                    ])

                    stock_transaction.save()

                    messages.success(request, success_message)
                    return redirect('adjustment')

    else:
        form = AdjustmentForm()

    return render(request, 'staff/adjustment.html', {
        'form': form
    })



    