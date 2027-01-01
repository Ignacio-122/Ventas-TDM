from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render , redirect
from app.forms import CustomUserCreationForm , CustomLoginForm, ProductoForm
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages

from app.models import DetallePedido, Pedido, Producto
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
            formulario.save()
            user = authenticate(username=formulario.cleaned_data["username"], password=formulario.cleaned_data["password1"])
            login(request,user)
            messages.success(request, "Te has registrado correctamente")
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
    pedido = get_object_or_404(Pedido, id=pedido_id)
    nuevo_estado = request.POST.get('estado')
    if nuevo_estado and nuevo_estado in dict(Pedido.ESTADOS_PEDIDO).keys():
        pedido.estado = nuevo_estado
        pedido.save()
        return redirect('pedidos_adm')
    return HttpResponse(status=400) 

def detalle_pedido(request, pedido_id):
    pedido = get_object_or_404(Pedido, id=pedido_id)
    productos = DetallePedido.objects.filter(pedido=pedido)
    context = {'pedido':pedido,'productos':productos}
    return render(request,"administrador/detalle-pedido.html", context)

