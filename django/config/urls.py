from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from apps.verificacion.template_views import (
    login_view, logout_view, home_view,
    formulario_crear, formulario_confirmar, formulario_confirmar_guardar,
    sala_verificacion, verificar_identidad,
    contrato_view, aceptar_contrato,
    sesion_estado, verificacion_rechazada,
    panel_gestor, panel_gestor_partial,
)

urlpatterns = [
    path('admin/', admin.site.urls),

    # Auth
    path('', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('home/', home_view, name='home'),

    # Formulario
    path('formulario/crear/', formulario_crear, name='formulario_crear'),
    path('formulario/confirmar/<int:formulario_id>/', formulario_confirmar, name='formulario_confirmar'),
    path('formulario/confirmar/<int:formulario_id>/guardar/', formulario_confirmar_guardar, name='formulario_confirmar_guardar'),

    # Verificacion
    path('verificacion/sala/<int:sesion_id>/', sala_verificacion, name='sala_verificacion'),
    path('verificacion/verificar/<int:sesion_id>/', verificar_identidad, name='verificar_identidad'),
    path('verificacion/contrato/<int:sesion_id>/', contrato_view, name='contrato_view'),
    path('verificacion/contrato/<int:sesion_id>/aceptar/', aceptar_contrato, name='aceptar_contrato'),
    path('verificacion/estado/<int:sesion_id>/', sesion_estado, name='sesion_estado'),
    path('verificacion/rechazado/', verificacion_rechazada, name='verificacion_rechazada'),

    # Panel gestor
    path('gestor/panel/', panel_gestor, name='panel_gestor'),
    path('gestor/panel/partial/', panel_gestor_partial, name='panel_gestor_partial'),

    # API (para uso futuro)
    path('api/formulario/', include('apps.formulario.urls')),
    path('api/verificacion/', include('apps.verificacion.urls')),
    path('api/usuarios/', include('apps.usuarios.urls')),

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
