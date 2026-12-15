from django.http import JsonResponse
from datetime import timedelta
from django.db.models.functions import TruncDate
from django.db.models import Count
from django.shortcuts import render
from django.db.models import Sum
from django.utils import timezone
from django.template.defaultfilters import first

from staff.models import Product, ProductTransaction, Customer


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

def sales(request):
    product = Product.objects.filter(is_active=True).order_by('-created_at')

    query = request.GET.get('q', '').strip()

    if query:
        product = product.filter(name__icontains=query) | product.filter(category__icontains=query)

    return render(request, 'staff/sales.html', {'product': product})