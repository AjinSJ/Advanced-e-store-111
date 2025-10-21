from django.shortcuts import render

# Create your views here.
# checkout/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.contrib import messages
from cart.models import Cart
from orders.models import Order
from django.views.decorators.http import require_POST
import json
import uuid
from decimal import Decimal

@login_required
def checkout_view(request):
    cart = get_object_or_404(Cart, user=request.user)
    cart_items = cart.items.select_related('product').all()
    
    if not cart_items:
        messages.warning(request, 'Your cart is empty!')
        return redirect('cart')
    
    # Calculate totals
    subtotal = cart.total_price
    shipping = Decimal('0.00') if subtotal > 50 else Decimal('5.00')
    tax = subtotal * Decimal('0.08')  # 8% tax
    total = subtotal + shipping + tax
    
    context = {
        'cart': cart,
        'cart_items': cart_items,
        'subtotal': subtotal,
        'shipping': shipping,
        'tax': tax,
        'total': total,
    }
    return render(request, 'checkout/checkout.html', context)

@require_POST
@login_required
def process_checkout(request):
    try:
        data = json.loads(request.body)
        cart = get_object_or_404(Cart, user=request.user)
        
        if not cart.items.exists():
            return JsonResponse({
                'success': False,
                'message': 'Your cart is empty!'
            }, status=400)
        
        # Validate required fields
        required_fields = ['shipping_address', 'billing_address', 'payment_method']
        for field in required_fields:
            if not data.get(field):
                return JsonResponse({
                    'success': False,
                    'message': f'Missing required field: {field}'
                }, status=400)
        
        # Calculate totals
        subtotal = cart.total_price
        shipping = Decimal('0.00') if subtotal > 50 else Decimal('5.00')
        tax = subtotal * Decimal('0.08')
        total = subtotal + shipping + tax
        
        # Create order
        order = Order.objects.create(
            user=request.user,
            order_number=str(uuid.uuid4().hex[:16].upper()),
            total_amount=total,
            shipping_address=data['shipping_address'],
            billing_address=data['billing_address'],
            payment_method=data['payment_method'],
            status='confirmed'
        )
        
        # Create order items
        for cart_item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=cart_item.product,
                quantity=cart_item.quantity,
                price=cart_item.product.final_price
            )
        
        # Clear cart
        cart.items.all().delete()
        
        return JsonResponse({
            'success': True,
            'message': 'Order placed successfully!',
            'order_number': order.order_number,
            'redirect_url': f'/orders/{order.order_number}/success/'
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': 'Error processing checkout.'
        }, status=400)

@login_required
def checkout_success(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    
    context = {
        'order': order
    }
    return render(request, 'checkout/success.html', context)