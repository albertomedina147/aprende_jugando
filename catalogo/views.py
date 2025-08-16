from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User  # Amor: import necesario para registro
from django.contrib import messages
from .models import Producto
import uuid
import qrcode
from io import BytesIO
import base64

# Página de inicio
def inicio(request):
    return render(request, 'inicio.html')

# Catálogo de productos
def catalogo(request):
    productos = Producto.objects.all()

    categoria = request.GET.get('categoria')
    if categoria:
        productos = productos.filter(categoria=categoria)  # ahora sí funciona

    query = request.GET.get('q')
    if query:
        productos = productos.filter(nombre__icontains=query)

    return render(request, 'catalogo.html', {'productos': productos})

# Detalle de un producto
def producto_detalle(request, id):
    producto = get_object_or_404(Producto, id=id)
    return render(request, 'producto_detalle.html', {'producto': producto})

# Página Acerca de
def acerca(request):
    return render(request, 'acerca.html')

# Página de Contacto
def contacto(request):
    return render(request, 'contacto.html')

# Top 10 productos
def top10(request):
    productos = Producto.objects.all().order_by('-ventas')[:10]
    return render(request, 'top10.html', {'productos': productos})

def carrito(request):
    if 'carrito' not in request.session:
        request.session['carrito'] = {}

    carrito_actual = request.session['carrito']

    if request.method == "POST":
        producto_id = request.POST.get('producto_id')
        accion = request.POST.get('accion')
        cantidad = request.POST.get('cantidad')

        if producto_id:
            if accion == "agregar":
                cantidad = int(cantidad) if cantidad else 1
                carrito_actual[producto_id] = cantidad
                messages.success(request, "Carrito actualizado exitosamente")
            elif accion == "eliminar":
                if producto_id in carrito_actual:
                    del carrito_actual[producto_id]
                    messages.success(request, "Producto eliminado del carrito")
        elif accion == "comprar":
            if carrito_actual:
                return redirect('generar_ticket')  # aquí debe existir la vista
            else:
                messages.error(request, "No hay productos en el carrito")

        request.session['carrito'] = carrito_actual

    productos_carrito = []
    total = 0
    for pid, cantidad in carrito_actual.items():
        producto = get_object_or_404(Producto, id=pid)
        producto.cantidad = cantidad
        producto.subtotal = producto.precio * cantidad
        total += producto.subtotal
        productos_carrito.append(producto)

    return render(request, 'carrito.html', {'productos_carrito': productos_carrito, 'total': total})


    return render(request, 'carrito.html', {
        'productos_carrito': productos_carrito,
        'total': total
    })


# Perfil del usuario
def perfil(request):
    return render(request, 'perfil.html')

# Detalles de la cuenta
def detalles_cuenta(request):
    return render(request, 'detalles_cuenta.html')

# Pedidos activos
def pedidos_activos(request):
    return render(request, 'pedidos_activos.html')

# CRUD de productos
def crud(request):
    productos = Producto.objects.all()
    if request.method == "POST":
        nombre = request.POST['nombre']
        descripcion = request.POST['descripcion']
        precio = request.POST['precio']
        imagen = request.FILES.get('imagen')

        producto = Producto(nombre=nombre, descripcion=descripcion, precio=precio, imagen=imagen)
        producto.save()
        messages.success(request, "Producto agregado exitosamente")
        return redirect('crud')

    return render(request, 'crud.html', {'productos': productos})

# Login
def login_view(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('crud' if user.is_staff else 'catalogo')
        else:
            messages.error(request, "Usuario o contraseña incorrectos")
    return render(request, 'login.html')

# Logout
def logout_view(request):
    logout(request)
    return redirect('login')

# Registro
def registro_view(request):
    if request.method == "POST":
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        password2 = request.POST['password2']

        if password != password2:
            messages.error(request, "Las contraseñas no coinciden")
        elif User.objects.filter(username=username).exists():
            messages.error(request, "El usuario ya existe")
        else:
            user = User.objects.create_user(username=username, email=email, password=password)
            user.save()
            login(request, user)
            return redirect('catalogo')
    return render(request, 'registro.html')

# Editar producto
def editar_producto(request, id):
    producto = get_object_or_404(Producto, id=id)
    if request.method == "POST":
        producto.nombre = request.POST['nombre']
        producto.descripcion = request.POST['descripcion']
        producto.precio = request.POST['precio']
        if request.FILES.get('imagen'):
            producto.imagen = request.FILES['imagen']
        producto.save()
        messages.success(request, "Producto actualizado correctamente")
        return redirect('crud')
    return render(request, 'editar_producto.html', {'producto': producto})

# Eliminar producto
def eliminar_producto(request, id):
    producto = get_object_or_404(Producto, id=id)
    producto.delete()
    messages.success(request, "Producto eliminado correctamente")
    return redirect('crud')

def generar_ticket(request):
    carrito_actual = request.session.get('carrito', {})
    if not carrito_actual:
        messages.error(request, "No hay productos en el carrito")
        return redirect('catalogo')

    productos_ticket = []
    total = 0
    for pid, cantidad in carrito_actual.items():
        producto = get_object_or_404(Producto, id=pid)
        producto.cantidad = cantidad
        producto.subtotal = producto.precio * cantidad
        total += producto.subtotal
        productos_ticket.append(producto)

    # Generar código QR
    codigo_ticket = str(uuid.uuid4())
    qr = qrcode.QRCode(box_size=3, border=2)
    qr.add_data(codigo_ticket)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    qr_base64 = base64.b64encode(buffer.getvalue()).decode()

    # Limpiar carrito
    request.session['carrito'] = {}

    return render(request, 'ticket.html', {
        'productos_ticket': productos_ticket,
        'total': total,
        'codigo_ticket': codigo_ticket,
        'qr_base64': qr_base64
    })


def top10(request):
    juegos_top = [
        {"puesto": 1, "nombre": "Juego de Matemáticas", "descripcion": "Desafía tu mente con operaciones rápidas.", "imagen": "https://cdn.pixabay.com/photo/2017/01/31/13/14/kids-2022700_960_720.png", "puntuacion": 5},
        {"puesto": 2, "nombre": "Juego de Ciencias", "descripcion": "Aprende sobre el mundo natural jugando.", "imagen": "https://cdn.pixabay.com/photo/2017/03/25/17/55/kids-2174073_960_720.png", "puntuacion": 4.8},
        {"puesto": 3, "nombre": "Juego de Historia", "descripcion": "Explora eventos históricos de forma divertida.", "imagen": "https://cdn.pixabay.com/photo/2016/12/19/10/16/child-1914250_960_720.png", "puntuacion": 4.7},
        {"puesto": 4, "nombre": "Juego de Inglés", "descripcion": "Mejora tu vocabulario y gramática.", "imagen": "https://cdn.pixabay.com/photo/2017/02/02/15/15/boy-2037257_960_720.png", "puntuacion": 4.6},
        {"puesto": 5, "nombre": "Juego de Geografía", "descripcion": "Conoce países, capitales y culturas.", "imagen": "https://cdn.pixabay.com/photo/2017/01/31/13/15/kids-2022702_960_720.png", "puntuacion": 4.6},
        {"puesto": 6, "nombre": "Juego de Arte", "descripcion": "Aprende sobre pintura, música y más.", "imagen": "https://cdn.pixabay.com/photo/2017/03/27/14/56/paint-2185469_960_720.png", "puntuacion": 4.5},
        {"puesto": 7, "nombre": "Juego de Lógica", "descripcion": "Resuelve acertijos y rompecabezas.", "imagen": "https://cdn.pixabay.com/photo/2016/11/14/04/00/board-game-1826360_960_720.png", "puntuacion": 4.5},
        {"puesto": 8, "nombre": "Juego de Programación", "descripcion": "Aprende a programar con retos divertidos.", "imagen": "https://cdn.pixabay.com/photo/2016/04/01/11/00/kids-1297366_960_720.png", "puntuacion": 4.4},
        {"puesto": 9, "nombre": "Juego de Química", "descripcion": "Experimentos y fórmulas fáciles de aprender.", "imagen": "https://cdn.pixabay.com/photo/2016/12/13/13/44/kids-1906301_960_720.png", "puntuacion": 4.3},
        {"puesto": 10, "nombre": "Juego de Lectura", "descripcion": "Mejora tu comprensión lectora con cuentos.", "imagen": "https://cdn.pixabay.com/photo/2016/12/20/20/20/child-1928664_960_720.png", "puntuacion": 4.2}
    ]
    return render(request, 'top10.html', {'juegos_top': juegos_top})

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.core.exceptions import ObjectDoesNotExist
from cuentas.models import Profile  # Ajusta el nombre de la app

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            try:
                # Si no tiene perfil, salta la excepción
                _ = user.profile
            except ObjectDoesNotExist:
                messages.error(request, 'Este usuario no tiene perfil creado.')
                return render(request, 'login.html', {'error': True})

            login(request, user)
            return redirect('perfil')
        else:
            messages.error(request, 'Usuario o contraseña incorrectos.')
            return render(request, 'login.html', {'error': True})

    return render(request, 'login.html')
