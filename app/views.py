from django.shortcuts import render , redirect
from app.forms import CustomPasswordResetForm, CustomUserCreationForm , CustomLoginForm
from django.contrib.auth import authenticate, login
from django.contrib import messages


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

def index(request):
    return render(request, 'pagina/index.html')
