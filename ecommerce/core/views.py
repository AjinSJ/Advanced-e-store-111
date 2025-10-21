from django.shortcuts import render
from django.views.generic import TemplateView
from products.models import Product
from .models import Banner

class HomeView(TemplateView):
    template_name = 'core/home.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['featured_products'] = Product.objects.filter(is_featured=True, is_active=True)[:8]
        context['new_products'] = Product.objects.filter(is_active=True).order_by('-created_at')[:8]
        context['trending_products'] = Product.objects.filter(is_trending=True, is_active=True)[:8]
        context['banners'] = Banner.objects.filter(is_active=True)
        return context

def about_view(request):
    return render(request, 'core/about.html')