
from django.shortcuts import render

# Página principal del carrito
def ver_carrito(request):
    return render(request, 'carrito/carrito.html')  # amor ❤️
