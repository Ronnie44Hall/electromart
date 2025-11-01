from django.shortcuts import render, get_object_or_404
from .models import Product

def homepage(request):
    products = Product.objects.all()[:4]  # show only a few items
    return render(request, 'products/homepage.html', {'products': products})

def product_list(request):
    products = Product.objects.all()
    return render(request, 'products/product_list.html', {'products': products})

def product_detail(request, id):
    product = Product.objects.get(id=id)
    return render(request, 'products/product_detail.html', {'product': product})


