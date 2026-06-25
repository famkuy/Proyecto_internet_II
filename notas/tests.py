from django.test import TestCase
from .models import Nota

class NotaModelTest(TestCase):
    def setUp(self):
        Nota.objects.create(
            titulo='Test Nota',
            contenido='Contenido de prueba',
            color='amarillo'
        )
    
    def test_nota_creada(self):
        nota = Nota.objects.get(titulo='Test Nota')
        self.assertEqual(nota.contenido, 'Contenido de prueba')
        self.assertFalse(nota.completada)
