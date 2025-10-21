from django.urls import path
from . import views

app_name = 'wishlist'

urlpatterns = [
    path('', views.WishlistView.as_view(), name='wishlist'),
    path('toggle/<int:product_id>/', views.ToggleWishlistView.as_view(), name='toggle_wishlist'),
    path('remove/<int:item_id>/', views.RemoveFromWishlistView.as_view(), name='remove_from_wishlist'),
    path('move-to-cart/<int:item_id>/', views.MoveToCartView.as_view(), name='move_to_cart'),
]