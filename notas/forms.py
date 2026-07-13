from django import forms
from .models import Nota, Empleado, Ficha, Tarea

class NotaForm(forms.ModelForm):
    class Meta:
        model = Nota
        fields = ['titulo', 'contenido', 'color']
        widgets = {
            'titulo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Título de la nota',
            }),
            'contenido': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Escriba su nota aquí...',
                'rows': 5,
            }),
            'color': forms.Select(attrs={
                'class': 'form-control',
            }),
        }

class EmpleadoForm(forms.ModelForm):
    class Meta:
        model = Empleado
        fields = ['nombre', 'puesto']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre del empleado',
            }),
            'puesto': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Puesto (opcional)',
            }),
        }

class FichaForm(forms.ModelForm):
    class Meta:
        model = Ficha
        fields = ['nota']
        widgets = {
            'nota': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Nota de fichaje (opcional)',
                'rows': 3,
            }),
        }


class TareaForm(forms.ModelForm):
    class Meta:
        model = Tarea
        fields = ['titulo', 'descripcion', 'color']
        widgets = {
            'titulo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Título de la tarea',
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Descripción de la tarea',
                'rows': 3,
            }),
            'color': forms.Select(attrs={
                'class': 'form-control',
            }),
        }
