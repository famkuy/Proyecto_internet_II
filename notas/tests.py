from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .models import Nota

User = get_user_model()

class NotaModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='usuario', password='1234')
        Nota.objects.create(
            titulo='Test Nota',
            contenido='Contenido de prueba',
            color='amarillo'
        )

    def test_nota_creada(self):
        nota = Nota.objects.get(titulo='Test Nota')
        self.assertEqual(nota.contenido, 'Contenido de prueba')
        self.assertFalse(nota.completada)

    def test_actualizar_posicion_guarda_en_bd(self):
        self.client.force_login(self.user)
        nota = Nota.objects.get(titulo='Test Nota')
        url = reverse('actualizar_posicion', args=[nota.pk])

        response = self.client.post(
            url,
            data='{"x": 120, "y": 80}',
            content_type='application/json',
            HTTP_X_CSRFTOKEN='testtoken'
        )

        self.assertEqual(response.status_code, 200)
        nota.refresh_from_db()
        self.assertEqual(nota.posicion_x, 120)
        self.assertEqual(nota.posicion_y, 80)


class NotaPermisosAdminTest(TestCase):
    def setUp(self):
        self.nota = Nota.objects.create(
            titulo='Nota protegida',
            contenido='Contenido protegido',
            color='amarillo'
        )
        self.usuario = User.objects.create_user(username='empleado', password='1234')
        self.admin = User.objects.create_user(username='admin', password='1234', is_staff=True, is_superuser=True)

    def test_editar_nota_requiere_admin(self):
        self.client.force_login(self.usuario)
        response = self.client.get(reverse('editar_nota', args=[self.nota.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith(reverse('login')))

    def test_eliminar_nota_requiere_admin(self):
        self.client.force_login(self.usuario)
        response = self.client.post(reverse('eliminar_nota', args=[self.nota.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith(reverse('login')))

    def test_admin_puede_ver_editar_nota(self):
        self.client.force_login(self.admin)
        response = self.client.get(reverse('editar_nota', args=[self.nota.pk]))
        self.assertEqual(response.status_code, 200)
