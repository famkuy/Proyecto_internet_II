from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.views import LoginView
from django.contrib import messages
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, HttpResponseBadRequest
from django.views.decorators.http import require_POST
import json

from .models import Nota, Empleado, Ficha, Tarea
from .forms import NotaForm, EmpleadoForm, FichaForm, TareaForm


class CustomLoginView(LoginView):
    template_name = 'notas/login.html'


@login_required
def dashboard(request):
    empleados = Empleado.objects.order_by('nombre')
    if request.method == 'POST':
        form = EmpleadoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Empleado creado correctamente.')
            return redirect('notas_home')
    else:
        form = EmpleadoForm()

    return render(request, 'notas/dashboard.html', {
        'empleados': empleados,
        'form': form,
    })


@login_required
def empleado_detalle(request, pk):
    empleado = get_object_or_404(Empleado, pk=pk)
    fichas = empleado.fichajes.all()
    tareas = empleado.tareas.filter(estado='open')
    form = FichaForm()
    tarea_form = TareaForm()
    es_admin = request.user.is_active and (request.user.is_staff or request.user.is_superuser)
    return render(request, 'notas/empleado_detalle.html', {
        'empleado': empleado,
        'fichas': fichas,
        'tareas': tareas,
        'form': form,
        'tarea_form': tarea_form,
        'es_admin': es_admin,
    })


def logout_view(request):
    logout(request)
    return redirect('login')


@user_passes_test(lambda u: u.is_active and (u.is_staff or u.is_superuser), login_url='login')
def editar_empleado(request, pk):
    empleado = get_object_or_404(Empleado, pk=pk)
    if request.method == 'POST':
        form = EmpleadoForm(request.POST, instance=empleado)
        if form.is_valid():
            form.save()
            messages.success(request, 'Empleado actualizado correctamente.')
            return redirect('notas_home')
    else:
        form = EmpleadoForm(instance=empleado)
    return render(request, 'notas/editar_empleado.html', {
        'empleado': empleado,
        'form': form,
    })


@user_passes_test(lambda u: u.is_active and (u.is_staff or u.is_superuser), login_url='login')
def eliminar_empleado(request, pk):
    empleado = get_object_or_404(Empleado, pk=pk)
    if request.method == 'POST':
        empleado.delete()
        messages.success(request, 'Empleado eliminado correctamente.')
        return redirect('notas_home')
    return render(request, 'notas/confirmar_eliminar_empleado.html', {
        'empleado': empleado,
    })


@login_required
@require_POST
def fichar_empleado(request, pk):
    empleado = get_object_or_404(Empleado, pk=pk)
    action = request.POST.get('action')
    nota = request.POST.get('nota', '').strip()

    if action not in ('in', 'out'):
        return HttpResponseBadRequest('Acción inválida.')

    ultima = empleado.ultima_ficha
    if action == 'in' and ultima and ultima.tipo == 'in':
        messages.error(request, 'Ya existe una entrada registrada. Debes marcar salida primero.')
        return redirect('empleado_detalle', pk=pk)

    if action == 'out' and (not ultima or ultima.tipo != 'in'):
        messages.error(request, 'No hay una entrada válida para marcar salida.')
        return redirect('empleado_detalle', pk=pk)

    Ficha.objects.create(empleado=empleado, tipo=action, nota=nota)
    messages.success(request, 'Fichaje guardado correctamente.')
    return redirect('empleado_detalle', pk=pk)


@login_required
@user_passes_test(lambda u: u.is_active and (u.is_staff or u.is_superuser), login_url='login')
@require_POST
def crear_tarea(request, pk):
    empleado = get_object_or_404(Empleado, pk=pk)
    tarea_form = TareaForm(request.POST)
    if tarea_form.is_valid():
        tarea = tarea_form.save(commit=False)
        tarea.empleado = empleado
        tarea.save()
        messages.success(request, 'Tarea creada correctamente.')
        return redirect('empleado_detalle', pk=pk)

    return render(request, 'notas/empleado_detalle.html', {
        'empleado': empleado,
        'fichas': empleado.fichajes.all(),
        'tareas': empleado.tareas.all(),
        'form': FichaForm(),
        'tarea_form': tarea_form,
        'es_admin': request.user.is_active and (request.user.is_staff or request.user.is_superuser),
    })


@login_required
@user_passes_test(lambda u: u.is_active and (u.is_staff or u.is_superuser), login_url='login')
def toggle_tarea(request, pk, tarea_pk):
    empleado = get_object_or_404(Empleado, pk=pk)
    tarea = get_object_or_404(Tarea, pk=tarea_pk, empleado=empleado)
    tarea.estado = 'done' if tarea.estado == 'open' else 'open'
    tarea.save()
    messages.success(request, 'Estado de la tarea actualizado.')
    return redirect('empleado_detalle', pk=pk)


@login_required
@user_passes_test(lambda u: u.is_active and (u.is_staff or u.is_superuser), login_url='login')
def editar_tarea(request, pk, tarea_pk):
    empleado = get_object_or_404(Empleado, pk=pk)
    tarea = get_object_or_404(Tarea, pk=tarea_pk, empleado=empleado)

    if request.method == 'POST':
        form = TareaForm(request.POST, instance=tarea)
        if form.is_valid():
            form.save()
            messages.success(request, 'Tarea actualizada correctamente.')
            return redirect('empleado_detalle', pk=pk)
    else:
        form = TareaForm(instance=tarea)

    return render(request, 'notas/editar_tarea.html', {
        'empleado': empleado,
        'tarea': tarea,
        'form': form,
    })


@login_required
@user_passes_test(lambda u: u.is_active and (u.is_staff or u.is_superuser), login_url='login')
def eliminar_tarea(request, pk, tarea_pk):
    empleado = get_object_or_404(Empleado, pk=pk)
    tarea = get_object_or_404(Tarea, pk=tarea_pk, empleado=empleado)
    tarea.delete()
    messages.success(request, 'Tarea eliminada correctamente.')
    return redirect('empleado_detalle', pk=pk)


@login_required
def pizarra(_request):
    return redirect('notas_home')


@login_required
def crear_nota(request):
    if request.method == 'POST':
        form = NotaForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('pizarra')
    else:
        form = NotaForm()
    return render(request, 'notas/crear_nota.html', {'form': form})


@login_required
@user_passes_test(lambda u: u.is_active and (u.is_staff or u.is_superuser), login_url='login')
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


@login_required
@user_passes_test(lambda u: u.is_active and (u.is_staff or u.is_superuser), login_url='login')
def eliminar_nota(_request, pk):
    nota = get_object_or_404(Nota, pk=pk)
    nota.delete()
    return redirect('pizarra')


@login_required
def marcar_completada(_request, pk):
    nota = get_object_or_404(Nota, pk=pk)
    nota.completada = not nota.completada
    nota.save()
    return redirect('pizarra')


@login_required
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


@login_required
def obtener_notas_json(_request):
    notas = list(Nota.objects.values(
        'id', 'titulo', 'contenido', 'color', 'completada', 'posicion_x', 'posicion_y', 'fecha_creacion'
    ))
    return JsonResponse(notas, safe=False)
