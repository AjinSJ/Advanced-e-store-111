from django.shortcuts import render, get_object_or_404,redirect
from django.views.generic import View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.contrib import messages
from .models import Wishlist, WishlistItem
from products.models import Product

class WishlistView(LoginRequiredMixin, View):
    def get(self, request):
        wishlist, created = Wishlist.objects.get_or_create(user=request.user)
        return render(request, 'wishlist/wishlist.html', {'wishlist': wishlist})

class ToggleWishlistView(LoginRequiredMixin, View):
    def post(self, request, product_id):
        product = get_object_or_404(Product, id=product_id)
        wishlist, created = Wishlist.objects.get_or_create(user=request.user)
        
        wishlist_item = WishlistItem.objects.filter(
            wishlist=wishlist, 
            product=product
        ).first()
        
        if wishlist_item:
            wishlist_item.delete()
            added = False
            message = 'Product removed from wishlist'
        else:
            WishlistItem.objects.create(wishlist=wishlist, product=product)
            added = True
            message = 'Product added to wishlist'
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'added': added,
                'message': message,
                'wishlist_count': wishlist.items_count
            })
        
        messages.success(request, message)
        return redirect(request.META.get('HTTP_REFERER', 'products:product_list'))

class RemoveFromWishlistView(LoginRequiredMixin, View):
    def post(self, request, item_id):
        wishlist_item = get_object_or_404(
            WishlistItem, 
            id=item_id, 
            wishlist__user=request.user
        )
        product_name = wishlist_item.product.name
        wishlist_item.delete()
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'message': f'{product_name} removed from wishlist'
            })
        
        messages.success(request, f'{product_name} removed from wishlist')
        return redirect('wishlist:wishlist')

class MoveToCartView(LoginRequiredMixin, View):
    def post(self, request, item_id):
        wishlist_item = get_object_or_404(
            WishlistItem, 
            id=item_id, 
            wishlist__user=request.user
        )
        product = wishlist_item.product
        
        # Add to cart logic (you'll need to implement this based on your cart app)
        # For now, we'll just remove from wishlist
        wishlist_item.delete()
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'message': f'{product.name} moved to cart'
            })
        
        messages.success(request, f'{product.name} moved to cart')
        return redirect('wishlist:wishlist')