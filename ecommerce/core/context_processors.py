from .models import Category

def categories(request):
    try:
        categories_list = Category.objects.filter(is_active=True)
        return {'categories': categories_list}
    except Exception as e:
        # Return empty list if there's any error
        return {'categories': []}