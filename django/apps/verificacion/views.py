from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from .models import SesionVerificacion
from .services import generar_token_jitsi, obtener_url_sala
from apps.formulario.models import Formulario


class UnirseSalaView(APIView):
    """El usuario o gestor obtiene su token JWT para unirse a la sala Jitsi."""
    permission_classes = [IsAuthenticated]

    def get(self, request, sesion_id):
        try:
            sesion = SesionVerificacion.objects.get(pk=sesion_id)
        except SesionVerificacion.DoesNotExist:
            return Response({'error': 'Sesion no encontrada'}, status=status.HTTP_404_NOT_FOUND)

        es_moderador = request.user.es_gestor()

        # Asignar gestor si aun no tiene uno
        if es_moderador and not sesion.gestor:
            sesion.gestor = request.user
            sesion.estado = 'en_curso'
            sesion.fecha_inicio = timezone.now()
            sesion.save()

        token = generar_token_jitsi(
            sala=str(sesion.sala_jitsi),
            usuario_nombre=request.user.get_full_name() or request.user.username,
            es_moderador=es_moderador,
        )

        return Response({
            'sala': str(sesion.sala_jitsi),
            'url_sala': obtener_url_sala(str(sesion.sala_jitsi)),
            'token_jitsi': token,
            'es_moderador': es_moderador,
        })


class VerificarIdentidadView(APIView):
    """El gestor marca la identidad como verificada y cierra la llamada."""
    permission_classes = [IsAuthenticated]

    def post(self, request, sesion_id):
        if not request.user.es_gestor():
            return Response({'error': 'Solo el gestor puede verificar'}, status=status.HTTP_403_FORBIDDEN)

        try:
            sesion = SesionVerificacion.objects.get(pk=sesion_id, gestor=request.user)
        except SesionVerificacion.DoesNotExist:
            return Response({'error': 'Sesion no encontrada'}, status=status.HTTP_404_NOT_FOUND)

        verificado = request.data.get('verificado', False)
        observaciones = request.data.get('observaciones', '')

        if verificado:
            sesion.estado = 'verificado'
            sesion.formulario.estado = 'verificado'
        else:
            sesion.estado = 'rechazado'
            sesion.formulario.estado = 'pendiente'

        sesion.fecha_fin = timezone.now()
        sesion.observaciones = observaciones
        sesion.formulario.save()
        sesion.save()

        return Response({
            'sesion_id': sesion.pk,
            'estado': sesion.estado,
            'contrato_habilitado': verificado,
            'mensaje': 'Identidad verificada. Contrato habilitado.' if verificado else 'Verificacion rechazada.',
        })


class AceptarContratoView(APIView):
    """El usuario acepta el contrato luego de la videollamada verificada."""
    permission_classes = [IsAuthenticated]

    def post(self, request, sesion_id):
        try:
            sesion = SesionVerificacion.objects.get(
                pk=sesion_id,
                formulario__usuario=request.user,
                estado='verificado',
            )
        except SesionVerificacion.DoesNotExist:
            return Response(
                {'error': 'Sesion no disponible o no verificada'},
                status=status.HTTP_404_NOT_FOUND
            )

        acepta = request.data.get('acepta', False)
        if not acepta:
            return Response({'error': 'Debe aceptar el contrato para continuar'}, status=status.HTTP_400_BAD_REQUEST)

        sesion.contrato_aceptado = True
        sesion.fecha_aceptacion_contrato = timezone.now()
        sesion.formulario.estado = 'completado'
        sesion.formulario.save()
        sesion.save()

        return Response({
            'sesion_id': sesion.pk,
            'contrato_aceptado': True,
            'fecha_aceptacion': sesion.fecha_aceptacion_contrato,
            'mensaje': 'Contrato aceptado. Informacion actualizada correctamente.',
        })
