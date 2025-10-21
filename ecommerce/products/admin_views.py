# products/admin_views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import JsonResponse
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.db.models import Q, Count, Sum
import json
from .models import Product, Category, Brand, ProductReview
from .forms import ProductForm, CategoryForm, BrandForm

@login_required
@user_passes_test(lambda u: u.is_staff)
def product_management(request):
    products = Product.objects.select_related('category', 'brand').all()
    
    # Filters
    category_filter = request.GET.get('category')
    stock_filter = request.GET.get('stock')
    status_filter = request.GET.get('status')
    search_query = request.GET.get('q')
    
    if category_filter:
        products = products.filter(category_id=category_filter)
    
    if stock_filter == 'low':
        products = products.filter(stock__lt=10)
    elif stock_filter == 'out':
        products = products.filter(stock=0)
    elif stock_filter == 'high':
        products = products.filter(stock__gte=50)
    
    if status_filter:
        products = products.filter(is_active=(status_filter == 'active'))
    
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(category__name__icontains=search_query) |
            Q(brand__name__icontains=search_query)
        )
    
    # Statistics
    total_products = Product.objects.count()
    active_products = Product.objects.filter(is_active=True).count()
    low_stock_count = Product.objects.filter(stock__lt=10).count()
    out_of_stock_count = Product.objects.filter(stock=0).count()
    
    context = {
        'products': products,
        'categories': Category.objects.all(),
        'total_products': total_products,
        'active_products': active_products,
        'low_stock_count': low_stock_count,
        'out_of_stock_count': out_of_stock_count,
    }
    return render(request, 'admin/product_management.html', context)

@login_required
@user_passes_test(lambda u: u.is_staff)
def product_create(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save()
            messages.success(request, f'Product "{product.name}" created successfully!')
            return redirect('product_management')
    else:
        form = ProductForm()
    
    context = {
        'form': form,
        'title': 'Create New Product'
    }
    return render(request, 'admin/product_form.html', context)

@login_required
@user_passes_test(lambda u: u.is_staff)
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            product = form.save()
            messages.success(request, f'Product "{product.name}" updated successfully!')
            return redirect('product_management')
    else:
        form = ProductForm(instance=product)
    
    context = {
        'form': form,
        'title': f'Edit Product: {product.name}',
        'product': product
    }
    return render(request, 'admin/product_form.html', context)

@require_POST
@login_required
@user_passes_test(lambda u: u.is_staff)
def product_toggle_status(request, pk):
    product = get_object_or_404(Product, pk=pk)
    product.is_active = not product.is_active
    product.save()
    
    action = "activated" if product.is_active else "deactivated"
    return JsonResponse({
        'success': True,
        'message': f'Product {action} successfully!',
        'is_active': product.is_active
    })

@require_POST
@login_required
@user_passes_test(lambda u: u.is_staff)
def product_bulk_action(request):
    try:
        data = json.loads(request.body)
        product_ids = data.get('product_ids', [])
        action = data.get('action')
        
        if action == 'activate':
            Product.objects.filter(id__in=product_ids).update(is_active=True)
            message = f'{len(product_ids)} products activated'
        elif action == 'deactivate':
            Product.objects.filter(id__in=product_ids).update(is_active=False)
            message = f'{len(product_ids)} products deactivated'
        elif action == 'delete':
            Product.objects.filter(id__in=product_ids).delete()
            message = f'{len(product_ids)} products deleted'
        else:
            return JsonResponse({'success': False, 'message': 'Invalid action'})
        
        return JsonResponse({'success': True, 'message': message})
        
    except Exception as e:
        return JsonResponse({'success': False, 'message': 'Error performing bulk action'})

@login_required
@user_passes_test(lambda u: u.is_staff)
def category_management(request):
    categories = Category.objects.annotate(
        product_count=Count('product')
    ).all()
    
    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category created successfully!')
            return redirect('category_management')
    else:
        form = CategoryForm()
    
    context = {
        'categories': categories,
        'form': form
    }
    return render(request, 'admin/category_management.html', context)

@login_required
@user_passes_test(lambda u: u.is_staff)
def brand_management(request):
    brands = Brand.objects.annotate(
        product_count=Count('product')
    ).all()
    
    if request.method == 'POST':
        form = BrandForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Brand created successfully!')
            return redirect('brand_management')
    else:
        form = BrandForm()
    
    context = {
        'brands': brands,
        'form': form
    }
    return render(request, 'admin/brand_management.html', context)