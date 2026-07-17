from django.urls import path
from . import views

urlpatterns = [
    path('crear/', views.FormularioCreateView.as_view(), name='formulario-crear'),
    path('<int:pk>/', views.FormularioDetailView.as_view(), name='formulario-detalle'),
]
