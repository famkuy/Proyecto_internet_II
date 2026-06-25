from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, HttpResponseBadRequest
from django.views.decorators.http import require_POST
import json

from .models import Nota
from .forms import NotaForm


def pizarra(request):
    if request.method == 'POST':
        form = NotaForm(request.POST)
        if form.is_valid():
            nota = form.save(commit=False)
            
            # ==== CÁLCULO DE POSICIÓN AUTOMÁTICA A LA PAR ====
            total_notas = Nota.objects.count()
            nota.posicion_x = 50 + ((total_notas % 4) * 280)   # 4 notas por fila (separadas por 280px)
            nota.posicion_y = 150 + ((total_notas // 4) * 220) # Salta a la siguiente fila abajo
            
            nota.save()
            return redirect('pizarra')
    else:
        form = NotaForm()

    notas = Nota.objects.order_by('fecha_creacion')
    return render(request, 'notas/pizarra.html', {'notas': notas, 'form': form})


def crear_nota(request):
    if request.method == 'POST':
        form = NotaForm(request.POST)
        if form.is_valid():
            nota = form.save(commit=False)
            
            # ==== CÁLCULO DE POSICIÓN AUTOMÁTICA A LA PAR ====
            total_notas = Nota.objects.count()
            nota.posicion_x = 50 + ((total_notas % 4) * 280)
            nota.posicion_y = 150 + ((total_notas // 4) * 220)
            
            nota.save()
            return redirect('pizarra')
    else:
        form = NotaForm()
    return render(request, 'notas/crear_nota.html', {'form': form})


def editar_nota(request, pk):
    nota = get_object_or_404(Nota, pk=pk)
    if request.method == 'POST':
        form = NotaForm(request.POST, instance=nota)
        if form.is_valid():
            form.save()
            return redirect('pizarra')
    else:
        form = NotaForm(instance=nota)
    return render(request, 'notas/editar_nota.html', {'form': form, 'nota': nota})


def eliminar_nota(_request, pk):
    nota = get_object_or_404(Nota, pk=pk)
    nota.delete()
    return redirect('pizarra')


def marcar_completada(_request, pk):
    nota = get_object_or_404(Nota, pk=pk)
    nota.completada = not nota.completada
    nota.save()
    return redirect('pizarra')


@require_POST
def actualizar_posicion(request, pk):
    try:
        data = json.loads(request.body.decode('utf-8'))
        x = int(data.get('x', 0))
        y = int(data.get('y', 0))
    except (ValueError, TypeError, json.JSONDecodeError):
        return HttpResponseBadRequest('Datos inválidos')

    nota = get_object_or_404(Nota, pk=pk)
    nota.posicion_x = x
    nota.posicion_y = y
    nota.save()
    return JsonResponse({'status': 'ok'})


def obtener_notas_json(_request):
    notas = list(Nota.objects.values(
        'id', 'titulo', 'contenido', 'color', 'completada', 'posicion_x', 'posicion_y', 'fecha_creacion'
    ))
    return JsonResponse(notas, safe=False)