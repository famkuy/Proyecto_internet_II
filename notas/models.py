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


class Empleado(models.Model):
    nombre = models.CharField(max_length=120)
    puesto = models.CharField(max_length=100, blank=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    objects = models.Manager()

    class Meta:
        ordering = ['nombre']
        verbose_name = 'Empleado'
        verbose_name_plural = 'Empleados'

    def __str__(self):
        return self.nombre

    @property
    def ultima_ficha(self):
        return self.fichajes.order_by('-fecha_hora').first()

    def horas_acumuladas(self):
        from datetime import timedelta

        total = timedelta()
        fichas = list(self.fichajes.order_by('fecha_hora'))
        for idx in range(0, len(fichas), 2):
            entrada = fichas[idx]
            salida = fichas[idx + 1] if idx + 1 < len(fichas) else None
            if entrada.tipo == 'in' and salida and salida.tipo == 'out':
                total += salida.fecha_hora - entrada.fecha_hora
        return total.total_seconds() / 3600

    @property
    def tareas_abiertas(self):
        return self.tareas.filter(estado='open').count()


class Ficha(models.Model):
    TIPO_CHOICES = [
        ('in', 'Entrada'),
        ('out', 'Salida'),
    ]
    empleado = models.ForeignKey(Empleado, on_delete=models.CASCADE, related_name='fichajes')
    tipo = models.CharField(max_length=3, choices=TIPO_CHOICES)
    fecha_hora = models.DateTimeField(auto_now_add=True)
    nota = models.TextField(blank=True)
    objects = models.Manager()

    class Meta:
        ordering = ['-fecha_hora']
        verbose_name = 'Ficha de empleado'
        verbose_name_plural = 'Fichas de empleados'

    def __str__(self):
        return f"{self.empleado.nombre} {self.get_tipo_display()} {self.fecha_hora:%d/%m/%Y %H:%M}"


class Tarea(models.Model):
    ESTADO_CHOICES = [
        ('open', 'Abierta'),
        ('done', 'Completada'),
    ]
    COLOR_CHOICES = [
        ('amarillo', 'Amarillo'),
        ('rosa', 'Rosa'),
        ('celeste', 'Celeste'),
        ('verde', 'Verde'),
        ('naranja', 'Naranja'),
        ('purpura', 'Púrpura'),
    ]
    empleado = models.ForeignKey(Empleado, on_delete=models.CASCADE, related_name='tareas')
    titulo = models.CharField(max_length=150)
    descripcion = models.TextField(blank=True)
    color = models.CharField(max_length=20, choices=COLOR_CHOICES, default='amarillo')
    estado = models.CharField(max_length=5, choices=ESTADO_CHOICES, default='open')
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-fecha_creacion']
        verbose_name = 'Tarea TIC'
        verbose_name_plural = 'Tareas TIC'

    def __str__(self):
        return f"{self.empleado.nombre} - {self.titulo} ({self.get_estado_display()})"
