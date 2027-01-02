from unittest.mock import patch

from django.contrib.auth.models import User
from django.http import HttpResponse
from django.test import TestCase
from django.urls import reverse

from app.models import Pedido


class PedidoViewTests(TestCase):
    def setUp(self):
        self.usuario = User.objects.create_user(username="cliente", password="password")
        self.pedido = Pedido.objects.create(
            usuario=self.usuario,
            cantidad=1,
            total_pagar="100.00",
        )

    def test_actualizar_estado_pedido_uses_custom_primary_key(self):
        response = self.client.post(
            reverse(
                "actualizar_estado_pedido",
                kwargs={"pedido_id": self.pedido.id_pedido},
            ),
            {"estado": "en_camino"},
        )

        self.assertRedirects(response, reverse("listar_pedidos"))
        self.pedido.refresh_from_db()
        self.assertEqual(self.pedido.estado, "en_camino")

    def test_detalle_pedido_uses_custom_primary_key(self):
        with patch("app.views.render", return_value=HttpResponse()) as render:
            response = self.client.get(
                reverse(
                    "detalle_pedido",
                    kwargs={"pedido_id": self.pedido.id_pedido},
                )
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(render.call_args.args[1], "administrador/detalle-pedido.html")
        self.assertEqual(render.call_args.args[2]["pedido"], self.pedido)
