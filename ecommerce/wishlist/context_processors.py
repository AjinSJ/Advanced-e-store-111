from .models import Wishlist

def wishlist_items_count(request):
    if request.user.is_authenticated:
        wishlist = Wishlist.objects.filter(user=request.user).first()
        if wishlist:
            return {'wishlist_items_count': wishlist.items_count}
    return {'wishlist_items_count': 0}