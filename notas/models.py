from django.db import models

class Nota(models.Model):
    COLORES_CHOICES = [
        ('amarillo', 'Amarillo'),
        ('rosa', 'Rosa'),
        ('celeste', 'Celeste'),
        ('verde', 'Verde'),
        ('naranja', 'Naranja'),
        ('purpura', 'Púrpura'),
    ]
    
    titulo = models.CharField(max_length=100)
    contenido = models.TextField()
    color = models.CharField(max_length=20, choices=COLORES_CHOICES, default='amarillo')
    completada = models.BooleanField(default=False)
    objects = models.Manager()
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    posicion_x = models.IntegerField(default=0)  # Para guardar posición en la pizarra
    posicion_y = models.IntegerField(default=0)
    
    class Meta:
        ordering = ['-fecha_creacion']
        verbose_name = 'Nota'
        verbose_name_plural = 'Notas'
    
    def __str__(self) -> str:
        return str(self.titulo)
