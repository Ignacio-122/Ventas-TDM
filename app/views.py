from django.db.models import F
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render , redirect
from app.forms import CustomUserCreationForm , CustomLoginForm, ProductoForm
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages

from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.views.decorators.http import require_POST

from app.models import Carrito, DetallePedido, Pedido, Producto , DetalleCarrito
from django.contrib.auth.models import User

# Vistas de autenticación de los usuarios
def inicio_sesion(request):
    data = {
            'form': CustomLoginForm()
        }
    
    if request.method == 'POST':
        formulario = CustomLoginForm(data=request.POST)
        if formulario.is_valid():
            user = authenticate(username=formulario.cleaned_data["username"], password=formulario.cleaned_data["password"])
            if user is not None:
                login(request,user)
                messages.success(request, "Has iniciado sesión correctamente")
                return redirect(to="index")
            else:
                messages.error(request, "Usuario o contraseña incorrectos")
        data["form"] = formulario
    
    return render(request, 'autenticacion/inicio-sesion.html',data)

def registro(request):
    data = {
        'form': CustomUserCreationForm()
    }

    if request.method == 'POST':
        formulario = CustomUserCreationForm(data=request.POST)

        if formulario.is_valid():
            user = formulario.save()
            
            # Crear automáticamente su carrito
            Carrito.objects.get_or_create(
                usuario=user,
                activo=True
            )
            # Iniciar sesión
            user = authenticate(
                username=formulario.cleaned_data["username"],
                password=formulario.cleaned_data["password1"]
            )
            login(request, user)
            messages.success(
                request,
                "Te has registrado correctamente"
            )
            return redirect(to="index")
        data["form"] = formulario

    return render(request, 'autenticacion/registro.html', data)

def salir(request):
    logout(request)
    messages.info(request,'Sesion Cerrada')
    return redirect(to="index")

# vistas de la pagina principal
def index(request):
    return render(request, 'pagina/index.html')

def gomas(request):
    productos = Producto.objects.all()

    data={
        'productos': productos
    }
    return render(request, 'pagina/gomas.html', data)

def maderos(request):
    productos = Producto.objects.all()
    data = {
        'productos': productos
    }
    return render(request, 'pagina/maderos.html', data)

def zapatillas(request):
    productos = Producto.objects.all()
    data = {
        'productos': productos
    }
    return render(request, 'pagina/zapatillas.html', data)

def poleras(request):
    productos = Producto.objects.all()
    data = {
        'productos': productos
    }
    return render(request, 'pagina/poleras.html', data)

def detalle_producto(request, producto_id):
    producto = get_object_or_404(Producto, id_producto=producto_id)
    context = {'producto': producto}
    return render(request, 'pagina/detalle-producto.html', context)

def obtener_carrito(usuario):
    carrito, creado = Carrito.objects.get_or_create(
        usuario=usuario,
        activo=True
    )

    return carrito

def carrito_compra(request):
    carrito = obtener_carrito(request.user)

    detalles = carrito.detalles.select_related('producto')

    data = {
        'carrito': carrito,
        'detalles': detalles,
        'total': carrito.total
    }
    return render(request, 'pagina/carrito-compra.html',data)

@login_required
@require_POST
def agregar_carrito(request, producto_id):

    producto = get_object_or_404(
        Producto,
        id_producto=producto_id
    )

    carrito = obtener_carrito(request.user)

    try:
        cantidad = int(request.POST.get('cantidad', 1))
    except (ValueError, TypeError):
        messages.error(request, "Cantidad no válida")
        return redirect('detalle_producto', producto_id=producto_id)

    if cantidad < 1:
        messages.error(request, "La cantidad debe ser mayor a cero")
        return redirect('detalle_producto', producto_id=producto_id)

    detalle, creado = DetalleCarrito.objects.get_or_create(
        carrito=carrito,
        producto=producto,
        defaults={'cantidad': cantidad}
    )

    if not creado:
        detalle.cantidad += cantidad

    if detalle.cantidad > producto.stock:
        if creado:
            detalle.delete()

        messages.error(
            request,
            "No hay suficiente stock disponible"
        )
        return redirect('detalle_producto', producto_id=producto_id)

    detalle.save()

    messages.success(request, "Producto agregado al carrito")

    return redirect('carrito_compra')

@login_required
@require_POST
def modificar_cantidad(request, detalle_id):

    carrito = obtener_carrito(request.user)

    detalle = get_object_or_404(
        DetalleCarrito,
        id_detalle_carrito=detalle_id,
        carrito=carrito
    )

    try:
        cantidad = int(request.POST.get('cantidad', 1))
    except (ValueError, TypeError):
        messages.error(request, "Cantidad no válida")
        return redirect('carrito_compra')

    if cantidad < 1:
        messages.error(request, "La cantidad debe ser mayor a cero")

    elif cantidad > detalle.producto.stock:
        messages.error(request, "No hay suficiente stock")

    else:
        detalle.cantidad = cantidad
        detalle.save()

        messages.success(request, "Cantidad actualizada")

    return redirect('carrito_compra')

@login_required
@require_POST
def eliminar_carrito(request, detalle_id):

    carrito = obtener_carrito(request.user)

    detalle = get_object_or_404(
        DetalleCarrito,
        id_detalle_carrito=detalle_id,
        carrito=carrito
    )

    detalle.delete()

    messages.success(request, "Producto eliminado del carrito")

    return redirect('carrito_compra')

@login_required
@require_POST
@transaction.atomic
def confirmar_compra(request):

    # Obtener el carrito activo del usuario
    carrito = get_object_or_404(
        Carrito.objects.select_for_update(),
        usuario=request.user,
        activo=True
    )

    # Obtener los detalles del carrito
    detalles = list(
        carrito.detalles.select_related('producto')
    )

    if not detalles:
        messages.error(request, "Tu carrito está vacío")
        return redirect('carrito_compra')

    total_compra = 0
    cantidad_total = 0
    productos_compra = []

    # Comprobar stock y calcular total
    for detalle in detalles:

        producto = Producto.objects.select_for_update().get(
            id_producto=detalle.producto_id
        )

        if detalle.cantidad > producto.stock:
            messages.error(
                request,
                f"No hay suficiente stock de {producto.nombre}. "
                f"Stock disponible: {producto.stock}"
            )
            return redirect('carrito_compra')

        subtotal = producto.precio * detalle.cantidad

        total_compra += subtotal
        cantidad_total += detalle.cantidad

        productos_compra.append({
            'producto': producto,
            'cantidad': detalle.cantidad,
            'subtotal': subtotal
        })

    # Crear un único pedido
    pedido = Pedido.objects.create(
        usuario=request.user,
        cantidad=cantidad_total,
        total_pagar=total_compra
    )

    # Crear los detalles del pedido
    for item in productos_compra:

        DetallePedido.objects.create(
            pedido=pedido,
            producto=item['producto'],
            cantidad=item['cantidad'],
            subtotal=item['subtotal']
        )

        # Descontar stock
        item['producto'].stock -= item['cantidad']

        item['producto'].save(update_fields=['stock'])

    # Vaciar carrito
    carrito.detalles.all().delete()

    # Desactivar carrito utilizado
    carrito.activo = False
    carrito.save(update_fields=['activo'])

    messages.success(
        request,
        f"¡Compra realizada correctamente! "
        f"Tu número de pedido es #{pedido.id_pedido}"
    )

    return redirect('index')


# vistas del administrador

def agregar_producto(request):
    
    data = {
        'form': ProductoForm()
    }

    if request.method == 'POST':
        formulario = ProductoForm(data=request.POST, files=request.FILES)
        if formulario.is_valid():
            formulario.save()
            messages.success(request,"Producto agregado Correctamente")

            return redirect(to='listar_productos')
        else:
            data["form"] = formulario
    return render(request, 'administrador/agregar-producto.html',data)

def listar_productos(request):
    productos = Producto.objects.all()
    data={
        'productos': productos
    }
    return render(request, 'administrador/listar-productos.html', data)

def modificar_producto(request, id):
    producto = get_object_or_404(Producto, id_producto=id)

    data = {
        'form': ProductoForm(instance=producto)
    }
    if request.method == 'POST':
        formulario = ProductoForm(data=request.POST, instance=producto, files=request.FILES)
        
        if formulario.is_valid():
            formulario.save()
            messages.success(request,"Modificado Correctamente")
            data["mensaje"] = "Editado correctamente"
            return redirect(to="listar_productos")
        else:
            data["form"] = formulario

    return render(request, 'administrador/modificar-producto.html',data)

def eliminar_producto(request, id):

    producto = get_object_or_404(Producto, id_producto=id)

    producto.delete()
    messages.success(request,"Eliminado Correctamente")
    return redirect(to="listar_productos")

def listar_usuarios(request):
    Usuarios = User.objects.all()
    data={
            'usuarios': Usuarios
    }
    return render(request, 'administrador/listar-usuarios.html', data)

def listar_pedidos(request):
    Pedidos = Pedido.objects.all()
    data={
            'pedidos': Pedidos
    }
    
    return render(request, 'administrador/listar-pedidos.html', data)

def actualizar_estado_pedido(request, pedido_id):
    pedido = get_object_or_404(Pedido, id_pedido=pedido_id)
    nuevo_estado = request.POST.get('estado')
    if nuevo_estado and nuevo_estado in dict(Pedido.ESTADOS_PEDIDO).keys():
        pedido.estado = nuevo_estado
        pedido.save()
        messages.success(request,"Pedido actualizado correctamente")
        return redirect('listar_pedidos')
    return HttpResponse(status=400) 

def detalle_pedido(request, pedido_id):
    pedido = get_object_or_404(Pedido, id_pedido=pedido_id)
    productos = DetallePedido.objects.filter(pedido=pedido)
    context = {'pedido':pedido,'productos':productos}
    return render(request,"administrador/detalle-pedido.html", context)
