from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.db import transaction
from decimal import Decimal

from .models import Libro, Orden, DetalleOrden
from .forms import ClienteCreationForm

def index(request):
    libros = Libro.objects.all()
    context = {
        'libros': libros
    }
    return render(request, 'tienda/index.html', context)

def register(request):
    if request.user.is_authenticated:
        return redirect('index')
        
    if request.method == 'POST':
        form = ClienteCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('index')
    else:
        form = ClienteCreationForm()
        
    return render(request, 'tienda/register.html', {'form': form})

@require_POST
def add_to_cart(request):
    libro_id = request.POST.get('libro_id')
    cantidad = int(request.POST.get('cantidad', 1))
    libro = get_object_or_404(Libro, id=libro_id)
    
    cart = request.session.get('cart', {})
    
    if libro_id in cart:
        cart[libro_id] = cart[libro_id] + cantidad
    else:
        cart[libro_id] = cantidad
            
    request.session['cart'] = cart
    return redirect('view_cart')

def view_cart(request):
    cart = request.session.get('cart', {})
    cart_items = []
    subtotal = Decimal('0.00')
    
    for libro_id, cantidad in cart.items():
        libro = get_object_or_404(Libro, id=libro_id)
        item_subtotal = libro.precio * Decimal(cantidad)
        
        cart_items.append({
            'libro': libro,
            'cantidad': cantidad,
            'item_subtotal': item_subtotal,
            'id': libro_id
        })
        subtotal += item_subtotal
        
    impuestos = (subtotal * Decimal('0.16')).quantize(Decimal('0.01'))
    total = subtotal + impuestos
    
    context = {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'impuestos': impuestos,
        'total': total,
    }
    return render(request, 'tienda/cart_detail.html', context)

@require_POST
def update_cart(request):
    libro_id = request.POST.get('libro_id')
    cantidad = int(request.POST.get('cantidad'))
    
    cart = request.session.get('cart', {})
    
    if cantidad > 0:
        cart[libro_id] = cantidad
    else:
        if libro_id in cart:
            del cart[libro_id]
            
    request.session['cart'] = cart
    return redirect('view_cart')

@require_POST
def remove_from_cart(request):
    libro_id = request.POST.get('libro_id')
    cart = request.session.get('cart', {})
    
    if libro_id in cart:
        del cart[libro_id]
            
    request.session['cart'] = cart
    return redirect('view_cart')

@login_required
def checkout(request):
    cart = request.session.get('cart', {})
    if not cart:
        return redirect('index')

    subtotal = Decimal('0.00')
    cart_items_details = []
    for libro_id, cantidad in cart.items():
        libro = get_object_or_404(Libro, id=libro_id)
        subtotal += libro.precio * Decimal(cantidad)
        cart_items_details.append({'libro': libro, 'cantidad': cantidad})
        
    impuestos = (subtotal * Decimal('0.16')).quantize(Decimal('0.01'))
    total = subtotal + impuestos

    if request.method == 'POST':
        direccion_envio = request.POST.get('direccion_envio')
        
        try:
            with transaction.atomic():
                orden = Orden.objects.create(
                    cliente=request.user,
                    total=total,
                    estado='Pagado',
                    direccion_envio=direccion_envio
                )
                
                for item in cart_items_details:
                    libro = item['libro']
                    cantidad = item['cantidad']
                    
                    DetalleOrden.objects.create(
                        orden=orden,
                        libro=libro,
                        cantidad=cantidad,
                        precio_unidad=libro.precio
                    )
            
                request.session['cart'] = {}
                request.session['orden_id'] = orden.id
                
                return redirect('order_confirmation')
        
        except Exception as e:
            print(f"Error al guardar el pedido: {e}")

    context = {
        'subtotal': subtotal,
        'impuestos': impuestos,
        'total': total,
        'direccion_guardada': request.user.direccion
    }
    return render(request, 'tienda/checkout.html', context)

def order_confirmation(request):
    orden_id = request.session.get('orden_id')
    if not orden_id:
        return redirect('index')
            
    try:
        orden = Orden.objects.get(id=orden_id)
        context = {
            'orden': orden
        }
        if 'orden_id' in request.session:
            del request.session['orden_id']
    except Orden.DoesNotExist:
        context = {'orden': None}
    
    return render(request, 'tienda/order_confirmation.html', context)

@login_required
def mi_cuenta(request):
    ordenes = Orden.objects.filter(cliente=request.user).order_by('-fecha_orden')
    
    context = {
        'ordenes': ordenes
    }
    return render(request, 'tienda/mi_cuenta.html', context)