from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from apps.usuarios.models import Usuario
from apps.formulario.models import Formulario
from apps.verificacion.models import SesionVerificacion, ConfiguracionVerificacion
from apps.verificacion.services import generar_token_jitsi
from django.conf import settings
from django.utils import timezone


# ─── Auth ────────────────────────────────────────────────────────────────────

def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('home')
        return render(request, 'login.html', {'error': 'Usuario o contrasena incorrectos'})
    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def home_view(request):
    if request.user.es_gestor():
        return redirect('panel_gestor')
    return redirect('formulario_crear')


# ─── Formulario ──────────────────────────────────────────────────────────────

@login_required
def formulario_crear(request):
    if request.method == 'POST':
        # Leer configuracion desde el admin
        config = ConfiguracionVerificacion.get_config()
        requiere = config.requiere_verificacion

        formulario = Formulario.objects.create(
            usuario=request.user,
            requiere_verificacion=requiere,
            nombres=request.POST.get('nombres', ''),
            apellidos=request.POST.get('apellidos', ''),
            cedula=request.POST.get('cedula', ''),
            telefono=request.POST.get('telefono', ''),
            correo=request.POST.get('correo', ''),
            direccion=request.POST.get('direccion', ''),
        )

        if not requiere:
            formulario.estado = 'completado'
            formulario.save()
            return render(request, 'formulario/exito.html', {'formulario': formulario})

        # Asignar gestor libre automaticamente
        gestor = asignar_gestor()
        if not gestor:
            messages.warning(request, 'No hay gestores disponibles en este momento. Intente nuevamente.')
            formulario.delete()
            return redirect('formulario_crear')

        sesion = SesionVerificacion.objects.create(
            formulario=formulario,
            gestor=gestor,
            estado='pendiente',
        )
        formulario.estado = 'en_verificacion'
        formulario.save()

        return redirect('sala_verificacion', sesion_id=sesion.pk)

    return render(request, 'formulario/crear.html')


@login_required
def formulario_confirmar(request, formulario_id):
    try:
        formulario = Formulario.objects.get(pk=formulario_id, usuario=request.user)
    except Formulario.DoesNotExist:
        messages.error(request, 'Formulario no encontrado.')
        return redirect('formulario_crear')

    estado = request.GET.get('estado', 'rechazado')
    return render(request, 'formulario/confirmar.html', {
        'formulario': formulario,
        'estado': estado,
    })


@login_required
def formulario_confirmar_guardar(request, formulario_id):
    if request.method != 'POST':
        return redirect('formulario_crear')
    try:
        formulario = Formulario.objects.get(
            pk=formulario_id,
            usuario=request.user,
            estado='verificado'
        )
    except Formulario.DoesNotExist:
        messages.error(request, 'No se puede guardar este formulario.')
        return redirect('formulario_crear')

    formulario.estado = 'completado'
    formulario.save()
    return render(request, 'formulario/exito.html', {'formulario': formulario})


def asignar_gestor():
    """
    Retorna el gestor mas libre: sin sesiones en curso ni pendientes.
    Si hay varios libres, elige el que tiene menos sesiones historicas.
    """
    return Usuario.objects.filter(rol='gestor').exclude(
        sesiones_gestionadas__estado__in=['pendiente', 'en_curso']
    ).annotate(
        total=Count('sesiones_gestionadas')
    ).order_by('total').first()


# ─── Verificacion ─────────────────────────────────────────────────────────────

@login_required
def sala_verificacion(request, sesion_id):
    try:
        sesion = SesionVerificacion.objects.select_related(
            'formulario', 'gestor'
        ).get(pk=sesion_id)
    except SesionVerificacion.DoesNotExist:
        messages.error(request, 'Sesion no encontrada.')
        return redirect('home')

    # Iniciar sesion si el gestor entra por primera vez
    if request.user.es_gestor() and sesion.estado == 'pendiente':
        sesion.estado = 'en_curso'
        sesion.fecha_inicio = timezone.now()
        sesion.save()

    token = generar_token_jitsi(
        sala=str(sesion.sala_jitsi),
        usuario_nombre=request.user.get_full_name() or request.user.username,
        es_moderador=request.user.es_gestor(),
    )

    return render(request, 'verificacion/sala.html', {
        'sesion': sesion,
        'url_sala': f"https://{settings.JITSI_DOMAIN}/{sesion.sala_jitsi}",
    })


@login_required
def verificar_identidad(request, sesion_id):
    if not request.user.es_gestor():
        messages.error(request, 'No tiene permisos para esta accion.')
        return redirect('home')

    try:
        sesion = SesionVerificacion.objects.select_related('formulario').get(
            pk=sesion_id, gestor=request.user
        )
    except SesionVerificacion.DoesNotExist:
        messages.error(request, 'Sesion no encontrada.')
        return redirect('panel_gestor')

    if request.method == 'POST':
        verificado = request.POST.get('verificado') == '1'
        observaciones = request.POST.get('observaciones', '')

        sesion.fecha_fin = timezone.now()
        sesion.observaciones = observaciones

        if verificado:
            sesion.estado = 'verificado'
            sesion.formulario.estado = 'verificado'
            sesion.formulario.save()
            sesion.save()
            messages.success(request, 'Identidad verificada correctamente.')
        else:
            sesion.estado = 'rechazado'
            sesion.formulario.estado = 'pendiente'
            sesion.formulario.save()
            sesion.save()
            messages.warning(request, 'Verificacion rechazada.')

        return redirect('panel_gestor')

    return redirect('sala_verificacion', sesion_id=sesion_id)


@login_required
def contrato_view(request, sesion_id):
    try:
        sesion = SesionVerificacion.objects.select_related('formulario').get(
            pk=sesion_id,
            formulario__usuario=request.user,
            estado='verificado',
        )
    except SesionVerificacion.DoesNotExist:
        messages.error(request, 'No hay un contrato disponible para esta sesion.')
        return redirect('home')

    return render(request, 'verificacion/contrato.html', {'sesion': sesion})


@login_required
def aceptar_contrato(request, sesion_id):
    try:
        sesion = SesionVerificacion.objects.select_related('formulario').get(
            pk=sesion_id,
            formulario__usuario=request.user,
            estado='verificado',
        )
    except SesionVerificacion.DoesNotExist:
        messages.error(request, 'Sesion no valida.')
        return redirect('home')

    if request.method == 'POST':
        sesion.contrato_aceptado = True
        sesion.fecha_aceptacion_contrato = timezone.now()
        sesion.formulario.estado = 'completado'
        sesion.formulario.save()
        sesion.save()
        messages.success(request, 'Contrato aceptado. Informacion actualizada correctamente.')
        return render(request, 'formulario/exito.html', {'formulario': sesion.formulario})

    return redirect('contrato_view', sesion_id=sesion_id)


@login_required
def verificacion_rechazada(request):
    from django.contrib.auth import logout
    logout(request)
    return render(request, 'verificacion/rechazado.html')


@login_required
def sesion_estado(request, sesion_id):
    """Endpoint JSON para que el afiliado consulte el estado de su sesion."""
    from django.http import JsonResponse
    try:
        sesion = SesionVerificacion.objects.get(
            pk=sesion_id,
            formulario__usuario=request.user
        )
        return JsonResponse({'estado': sesion.estado})
    except SesionVerificacion.DoesNotExist:
        return JsonResponse({'estado': 'desconocido'})


# ─── Panel Gestor ─────────────────────────────────────────────────────────────

def _get_sesiones_gestor(user):
    """Retorna queryset de sesiones activas del gestor."""
    return SesionVerificacion.objects.select_related('formulario').filter(
        gestor=user,
        estado__in=['pendiente', 'en_curso']
    ).order_by('fecha_creacion')


@login_required
def panel_gestor(request):
    if not request.user.es_gestor():
        return redirect('formulario_crear')

    hoy = timezone.now().date()
    sesiones = _get_sesiones_gestor(request.user)

    return render(request, 'verificacion/panel_gestor.html', {
        'sesiones': sesiones,
        'ids_sesiones': list(sesiones.values_list('pk', flat=True)),
        'pendientes': sesiones.filter(estado='pendiente').count(),
        'en_curso': sesiones.filter(estado='en_curso').count(),
        'verificadas_hoy': SesionVerificacion.objects.filter(
            gestor=request.user,
            estado='verificado',
            fecha_fin__date=hoy
        ).count(),
    })


@login_required
def panel_gestor_partial(request):
    """Endpoint JSON para el polling automatico del panel."""
    import json
    from django.template.loader import render_to_string

    if not request.user.es_gestor():
        from django.http import JsonResponse
        return JsonResponse({'error': 'forbidden'}, status=403)

    from django.http import JsonResponse
    hoy = timezone.now().date()
    sesiones = _get_sesiones_gestor(request.user)
    ids = list(sesiones.values_list('pk', flat=True))

    html = render_to_string(
        'verificacion/partials/tabla_sesiones.html',
        {'sesiones': sesiones},
        request=request
    )

    return JsonResponse({
        'html': html,
        'ids_sesiones': ids,
        'pendientes': sesiones.filter(estado='pendiente').count(),
        'en_curso': sesiones.filter(estado='en_curso').count(),
        'verificadas_hoy': SesionVerificacion.objects.filter(
            gestor=request.user,
            estado='verificado',
            fecha_fin__date=hoy
        ).count(),
    })
