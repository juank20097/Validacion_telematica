from django.urls import path
from . import views

urlpatterns = [
    path('sala/<int:sesion_id>/', views.UnirseSalaView.as_view(), name='unirse-sala'),
    path('verificar/<int:sesion_id>/', views.VerificarIdentidadView.as_view(), name='verificar-identidad'),
    path('contrato/<int:sesion_id>/', views.AceptarContratoView.as_view(), name='aceptar-contrato'),
]
