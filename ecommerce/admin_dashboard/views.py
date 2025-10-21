from django.shortcuts import render

# Create your views here.
# admin_dashboard/views.py
from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import JsonResponse
from django.db.models import Count, Sum, Avg, Q
from django.utils import timezone
from datetime import timedelta
import json
from orders.models import Order, OrderItem
from products.models import Product, Category
from users.models import User
from cart.models import Cart

def admin_required(view_func):
    """Decorator to ensure user is admin/staff"""
    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff:
            return render(request, 'admin/access_denied.html')
        return view_func(request, *args, **kwargs)
    return wrapper

@login_required
@admin_required
def admin_dashboard(request):
    # Calculate time ranges
    today = timezone.now().date()
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)
    
    # Sales analytics
    total_sales = Order.objects.filter(status='delivered').aggregate(
        total=Sum('total_amount')
    )['total'] or 0
    
    weekly_sales = Order.objects.filter(
        status='delivered',
        created_at__gte=week_ago
    ).aggregate(total=Sum('total_amount'))['total'] or 0
    
    monthly_sales = Order.objects.filter(
        status='delivered',
        created_at__gte=month_ago
    ).aggregate(total=Sum('total_amount'))['total'] or 0
    
    # Order statistics
    total_orders = Order.objects.count()
    pending_orders = Order.objects.filter(status='pending').count()
    completed_orders = Order.objects.filter(status='delivered').count()
    
    # User statistics
    total_users = User.objects.count()
    new_users_week = User.objects.filter(date_joined__gte=week_ago).count()
    
    # Product statistics
    total_products = Product.objects.count()
    low_stock_products = Product.objects.filter(stock__lt=10).count()
    out_of_stock_products = Product.objects.filter(stock=0).count()
    
    # Recent orders
    recent_orders = Order.objects.select_related('user').order_by('-created_at')[:10]
    
    # Top selling products
    top_products = Product.objects.annotate(
        total_sold=Sum('orderitem__quantity')
    ).order_by('-total_sold')[:5]
    
    # Sales chart data (last 30 days)
    sales_data = []
    for i in range(30):
        date = today - timedelta(days=29-i)
        daily_sales = Order.objects.filter(
            status='delivered',
            created_at__date=date
        ).aggregate(total=Sum('total_amount'))['total'] or 0
        sales_data.append({
            'date': date.strftime('%Y-%m-%d'),
            'sales': float(daily_sales)
        })
    
    context = {
        'total_sales': total_sales,
        'weekly_sales': weekly_sales,
        'monthly_sales': monthly_sales,
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'completed_orders': completed_orders,
        'total_users': total_users,
        'new_users_week': new_users_week,
        'total_products': total_products,
        'low_stock_products': low_stock_products,
        'out_of_stock_products': out_of_stock_products,
        'recent_orders': recent_orders,
        'top_products': top_products,
        'sales_data': json.dumps(sales_data),
    }
    
    return render(request, 'admin/dashboard.html', context)

@login_required
@admin_required
def get_dashboard_stats(request):
    """API endpoint for real-time dashboard stats"""
    # Real-time calculations
    today = timezone.now().date()
    
    # Today's sales
    today_sales = Order.objects.filter(
        status='delivered',
        created_at__date=today
    ).aggregate(total=Sum('total_amount'))['total'] or 0
    
    # Today's orders
    today_orders = Order.objects.filter(created_at__date=today).count()
    
    # New users today
    new_users_today = User.objects.filter(date_joined__date=today).count()
    
    # Abandoned carts
    abandoned_carts = Cart.objects.filter(
        updated_at__lt=timezone.now() - timedelta(hours=24)
    ).count()
    
    return JsonResponse({
        'today_sales': float(today_sales),
        'today_orders': today_orders,
        'new_users_today': new_users_today,
        'abandoned_carts': abandoned_carts,
    })

@login_required
@admin_required
def order_management(request):
    orders = Order.objects.select_related('user').prefetch_related('items').order_by('-created_at')
    
    # Filtering
    status_filter = request.GET.get('status')
    if status_filter:
        orders = orders.filter(status=status_filter)
    
    context = {
        'orders': orders,
        'status_choices': Order.ORDER_STATUS,
    }
    return render(request, 'admin/order_management.html', context)

@login_required
@admin_required
def product_management(request):
    products = Product.objects.select_related('category', 'brand').all()
    
    # Filtering
    category_filter = request.GET.get('category')
    if category_filter:
        products = products.filter(category_id=category_filter)
    
    stock_filter = request.GET.get('stock')
    if stock_filter == 'low':
        products = products.filter(stock__lt=10)
    elif stock_filter == 'out':
        products = products.filter(stock=0)
    
    context = {
        'products': products,
        'categories': Category.objects.all(),
    }
    return render(request, 'admin/product_management.html', context)

@login_required
@admin_required
def user_management(request):
    users = User.objects.all().order_by('-date_joined')
    
    context = {
        'users': users,
    }
    return render(request, 'admin/user_management.html', context)