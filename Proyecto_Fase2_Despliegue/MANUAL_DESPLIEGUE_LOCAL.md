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

La construccion y ejecucion de las imagenes Docker fue validada satisfactoriamente en Docker Desktop el 1 de diciembre de 2026.

Las pruebas realizadas en Google Colab no sustituyen
las pruebas de ejecucion dentro de los contenedores.

## 11. Pruebas automatizadas mediante Docker

Alternativa validada en Windows sin Python instalado localmente. Desde la carpeta raiz del proyecto, con los servicios Docker Compose en funcionamiento, ejecutar en PowerShell:

```powershell
docker run --rm --network banca-fase2_banca-network -e API_URL=http://backend:8000 -v "${PWD}:/proyecto:ro" -w /proyecto --user root banca-backend:1.0.0 sh -c "pip install --no-cache-dir -r tests/requirements.txt && python -m pytest tests/ -v -s -p no:cacheprovider"
```

El contenedor temporal monta los archivos del proyecto en modo de solo lectura. La instalacion de dependencias no modifica la imagen original. El nombre de la red corresponde a la configuracion validada.

## 12. Resultados de la validacion local

Fecha: 1 de diciembre de 2026.

| Indicador | Resultado |
|---|---|
| Construccion de imagenes | 2 de 2 correctas |
| Contenedores saludables | 2 de 2 |
| Integracion FastAPI y Streamlit | Satisfactoria |
| Pruebas manuales de prediccion | 8 de 8 satisfactorias |
| Pruebas automatizadas de API | 42 aprobadas |
| Pruebas automatizadas del modelo | 3 aprobadas |
| Total de pruebas automatizadas | 45 aprobadas, 0 fallos |
| Tiempo de ejecucion de Pytest | 3.93 segundos |
| Registros de validacion historica | 9039 |
| Concordancia de clasificaciones | 100% |
| Paridad de puntuaciones | Tolerancia absoluta 1e-12 |

La concordancia del 100% corresponde a la reproduccion de predicciones de referencia, no a una exactitud predictiva del 100%. Los resultados respaldan la viabilidad tecnica del despliegue local academico, no una autorizacion para produccion bancaria.

## 13. Documentacion complementaria

- [Manual de despliegue en la nube](MANUAL_DESPLIEGUE_NUBE.md)
- [Descripcion general](README.md)
- [Evidencias de validacion local](evidencias/validacion_local/)
- [Resultados tecnicos](resultados/)
- [Pruebas automatizadas](tests/)

Repositorio: https://github.com/raco-dot/Actividad5-Banca-MLflow/tree/main/Proyecto_Fase2_Despliegue

El despliegue en la nube es una propuesta tecnica, no una implementacion ejecutada.
