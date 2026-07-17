from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from .models import Formulario
from .serializers import FormularioSerializer
from apps.verificacion.models import SesionVerificacion


class FormularioCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = FormularioSerializer(data=request.data)
        if serializer.is_valid():
            formulario = serializer.save(usuario=request.user)

            # Si requiere verificacion, se crea la sesion y se bloquea hasta verificar
            if formulario.requiere_verificacion:
                sesion = SesionVerificacion.objects.create(formulario=formulario)
                formulario.estado = 'en_verificacion'
                formulario.save()
                return Response({
                    'formulario_id': formulario.pk,
                    'requiere_verificacion': True,
                    'sesion_id': sesion.pk,
                    'sala_jitsi': sesion.sala_jitsi,
                    'mensaje': 'Se iniciara una videollamada de verificacion',
                }, status=status.HTTP_201_CREATED)

            # Sin verificacion, se completa directamente
            formulario.estado = 'completado'
            formulario.save()
            return Response({
                'formulario_id': formulario.pk,
                'requiere_verificacion': False,
                'mensaje': 'Formulario guardado correctamente',
            }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class FormularioDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            formulario = Formulario.objects.get(pk=pk, usuario=request.user)
        except Formulario.DoesNotExist:
            return Response({'error': 'No encontrado'}, status=status.HTTP_404_NOT_FOUND)
        serializer = FormularioSerializer(formulario)
        return Response(serializer.data)
