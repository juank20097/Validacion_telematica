# Verificacion Telematica - IESS SDNAS

Sistema de verificacion de actualizacion de informacion con videollamada Jitsi integrada.

## Flujo principal

```
Formulario
  |
  |-- switch = FALSE --> guarda informacion directamente
  |
  `-- switch = TRUE
        |
        |--> Se crea SesionVerificacion con sala Jitsi unica (UUID)
        |--> Gestor y usuario se unen a la sala via token JWT
        |--> Gestor verifica identidad en vivo
        |--> Gestor marca "verificado" --> se habilita el contrato
        `--> Usuario acepta contrato --> informacion guardada
```

## Arquitectura de ejecucion

```
[Windows local]
  └── Django runserver :8000        ← corre directo en la maquina
  └── PostgreSQL :5432              ← 192.168.114.168 (ya instalado)

[Docker]
  └── Jitsi Meet :8443              ← solo Jitsi en contenedores
```

## Levantar Jitsi (Docker)

```bash
docker-compose up -d
```

## Levantar Django (local)

```bash
# 1. Entrar a la carpeta django
cd django

# 2. Crear entorno virtual
python -m venv venv
venv\Scripts\activate        # Windows

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Copiar variables de entorno
copy ..\.env .env

# 5. Migraciones
python manage.py makemigrations
python manage.py migrate

# 6. Crear superusuario
python manage.py createsuperuser

# 7. Correr servidor
python manage.py runserver
```

## Servicios

| Servicio     | Donde corre  | Puerto  |
|--------------|--------------|---------|
| Django API   | Local        | :8000   |
| PostgreSQL   | 192.168.114.168 | :5432 |
| Jitsi Meet   | Docker       | :8443   |

## Endpoints principales

| Metodo | URL                                    | Descripcion                    |
|--------|----------------------------------------|--------------------------------|
| POST   | /api/usuarios/login/                   | Autenticacion                  |
| POST   | /api/formulario/crear/                 | Crear formulario (con switch)  |
| GET    | /api/formulario/{id}/                  | Ver formulario                 |
| GET    | /api/verificacion/sala/{sesion_id}/    | Obtener token sala Jitsi       |
| POST   | /api/verificacion/verificar/{id}/      | Gestor verifica identidad      |
| POST   | /api/verificacion/contrato/{id}/       | Usuario acepta contrato        |
