# Proyecto Fase II - Despliegue local

## Inteligencia Comercial Bancaria

Aplicacion academica de prediccion de contratacion
de depositos bancarios.

## Arquitectura

- Frontend: Streamlit.
- Backend: FastAPI.
- Modelo: Random Forest.
- Umbral de decision: 0.14.
- Contenerizacion: Docker.
- Coordinacion de servicios: Docker Compose.

## Requisitos

- Docker Engine o Docker Desktop operativo.
- Docker Compose V2.
- Conexion a Internet.
- Espacio suficiente en disco.
- Puertos locales 8000 y 8501 disponibles.

## 1. Verificacion del entorno

    docker --version
    docker compose version
    docker info

## 2. Validacion de la configuracion

Desde la carpeta raiz del proyecto:

    docker compose config

## 3. Construccion de las imagenes

    docker compose build

## 4. Inicio de los servicios

    docker compose up -d

## 5. Verificacion de los contenedores

    docker compose ps
    docker compose images

## 6. Acceso a la aplicacion

- Streamlit: http://localhost:8501
- FastAPI: http://localhost:8000
- Swagger: http://localhost:8000/docs
- Health: http://localhost:8000/health
- Modelo: http://localhost:8000/model-info

## 7. Consulta de registros

    docker compose logs backend
    docker compose logs frontend

## 8. Pruebas automatizadas

Con Python instalado en el equipo local:

    python -m pip install -r tests/requirements.txt
    python -m pytest tests/ -v

El backend debe estar disponible en:

http://127.0.0.1:8000

## 9. Reinicio de los servicios

    docker compose restart

## 10. Detencion de los servicios

    docker compose down

## Limitaciones

La aplicacion utiliza exclusivamente datos publicos
de UCI Bank Marketing con fines academicos.

El modelo no se encuentra aprobado para produccion.

La construccion y ejecucion efectiva de las imagenes
Docker se encuentra pendiente de validacion local.

Las pruebas realizadas en Google Colab no sustituyen
las pruebas de ejecucion dentro de los contenedores.
