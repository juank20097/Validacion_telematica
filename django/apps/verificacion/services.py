import jwt
import time
from django.conf import settings


def generar_token_jitsi(sala: str, usuario_nombre: str, es_moderador: bool = False) -> str:
    """
    Genera un JWT para autenticacion en la sala Jitsi.
    El moderador (gestor) tiene control de la sala.
    """
    ahora = int(time.time())
    payload = {
        'iss': settings.JITSI_APP_ID,
        'sub': settings.JITSI_DOMAIN,
        'aud': 'jitsi',
        'room': sala,
        'iat': ahora,
        'exp': ahora + 3600,  # 1 hora de validez
        'context': {
            'user': {
                'name': usuario_nombre,
                'moderator': es_moderador,
            }
        }
    }
    token = jwt.encode(payload, settings.JITSI_APP_SECRET, algorithm='HS256')
    return token


def obtener_url_sala(sala: str) -> str:
    """Retorna la URL completa de la sala Jitsi."""
    return f"https://{settings.JITSI_DOMAIN}/{sala}"
