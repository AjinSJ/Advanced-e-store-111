from django.shortcuts import render, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.contrib import messages
from django.http import JsonResponse
from .models import Order, OrderItem
from .forms import OrderCreateForm
from cart.models import Cart

from django.views.generic import ListView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin

class OrderListView(LoginRequiredMixin, ListView):
    model = Order
    template_name = 'orders/order_list.html'
    context_object_name = 'orders'
    paginate_by = 10
    
    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).order_by('-created_at')

class OrderDetailView(LoginRequiredMixin, DetailView):
    model = Order
    template_name = 'orders/order_detail.html'
    context_object_name = 'order'
    
    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)

from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import CreateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.contrib import messages
from .models import Order, OrderItem
from .forms import OrderCreateForm
from cart.models import Cart  # Add this import

class OrderCreateView(LoginRequiredMixin, CreateView):
    model = Order
    form_class = OrderCreateForm
    template_name = 'orders/order_create.html'
    success_url = reverse_lazy('orders:order_list')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Get the user's cart
        cart = get_object_or_404(Cart, user=self.request.user)
        context['cart'] = cart
        return context
    
    def form_valid(self, form):
        cart = get_object_or_404(Cart, user=self.request.user)
        
        if cart.total_items == 0:
            messages.error(self.request, 'Your cart is empty!')
            return redirect('cart:cart')
        
        order = form.save(commit=False)
        order.user = self.request.user
        order.total_amount = cart.total_price
        order.save()
        
        # Create order items from cart
        for cart_item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=cart_item.product,
                quantity=cart_item.quantity,
                price=cart_item.product.price
            )
        
        # Clear the cart
        cart.items.all().delete()
        
        messages.success(self.request, f'Order #{order.order_number} created successfully!')
        return super().form_valid(form)
    
    def get_initial(self):
        initial = super().get_initial()
        user = self.request.user
        initial['shipping_address'] = user.address
        initial['billing_address'] = user.address
        return initial

def order_tracking(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    return render(request, 'orders/order_tracking.html', {'order': order})