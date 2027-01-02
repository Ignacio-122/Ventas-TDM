from decimal import Decimal

from django.db import models
from django.contrib.auth.models import User


# Create your models here.

class Producto(models.Model):

    class TipoProducto(models.TextChoices):
        GOMA = 'Goma', 'Goma'
        MADERO = 'Madero', 'Madero'
        ZAPATILLA = 'Zapatilla', 'Zapatilla'
        POLERA = 'Polera', 'Polera'

    id_producto = models.AutoField(primary_key=True)
    tipo_producto = models.CharField(
        max_length=100,
        choices=TipoProducto.choices
    )
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField()
    foto = models.ImageField(upload_to='productos/')
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.IntegerField()
    fecha_registro = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre
 
class Carrito(models.Model):

    id_carrito = models.AutoField(primary_key=True)

    usuario = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='carritos'
    )

    fecha_creacion = models.DateTimeField(auto_now_add=True)

    activo = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['usuario'],
                condition=models.Q(activo=True),
                name='un_carrito_activo_por_usuario'
            )
        ]

    def __str__(self):
        return f"Carrito de {self.usuario.username}"

    @property
    def total(self):
        return sum(
            (detalle.subtotal for detalle in self.detalles.all()),
            Decimal('0.00')
        )
    @property
    def total_unidades(self):
        return sum(
            detalle.cantidad for detalle in self.detalles.all()
        )   
        
        
class DetalleCarrito(models.Model):

    id_detalle_carrito = models.AutoField(primary_key=True)

    carrito = models.ForeignKey(
        Carrito,
        on_delete=models.CASCADE,
        related_name='detalles'
    )

    producto = models.ForeignKey(
        Producto,
        on_delete=models.CASCADE
    )

    cantidad = models.PositiveIntegerField(default=1)

    @property
    def subtotal(self):
        return self.producto.precio * self.cantidad

    def __str__(self):
        return f"{self.producto.nombre} x {self.cantidad}"
    
class Pedido(models.Model):

    ESTADOS_PEDIDO = [
        ('pendiente', 'Pendiente'),
        ('en_camino', 'En camino'),
        ('completado', 'Completado'),
    ]

    id_pedido = models.AutoField(primary_key=True)

    usuario = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    cantidad = models.IntegerField()

    total_pagar = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    estado = models.CharField(
        max_length=20,
        choices=ESTADOS_PEDIDO,
        default='pendiente',
    )

    fecha_pedido = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Pedido #{self.id_pedido} - {self.usuario.username}"

class DetallePedido(models.Model):
    id_detalle_pedido = models.AutoField(primary_key=True)
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE)
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
    cantidad = models.IntegerField()
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"Detalle del pedido {self.pedido.id_pedido} - {self.producto.nombre}"
