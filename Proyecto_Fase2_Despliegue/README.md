# Proyecto final | Fase II - Despliegue

## Inteligencia Comercial Bancaria

**Universidad:** Tecmilenio
**Materia:** Gestión de Proyectos de Inteligencia Artificial

## 1. Objetivo

Implementar y validar el despliegue local de una solución académica de inteligencia artificial para la predicción de contratación de depósitos bancarios, mediante una arquitectura contenerizada y reproducible.

## 2. Arquitectura tecnológica

- Docker y Docker Compose.
- FastAPI como servicio de inferencia.
- Streamlit como interfaz de usuario.
- Random Forest como modelo candidato.
- Pytest para pruebas automatizadas.
- Git y GitHub para control de versiones.

## 3. Modelo desplegado

Se utiliza el modelo Random Forest seleccionado en la Actividad 6, con un umbral de decisión de 0.14 y 15 variables predictoras.

La variable duration permanece excluida para evitar fuga temporal de información.

| Métrica histórica | Resultado |
|---|---:|
| Accuracy | 83.76% |
| Precision | 38.00% |
| Recall | 61.34% |
| F1-score | 46.93% |
| ROC-AUC | 80.33% |

## 4. Estructura del proyecto

- backend/: API, inferencia y validación de entradas.
- frontend/: interfaz de usuario.
- modelos/: modelo entrenado y configuración.
- datos_prueba/: datos para validación.
- tests/: pruebas automatizadas.
- evidencias/: evidencias técnicas.
- resultados/: resultados de las validaciones.
- compose.yaml: configuración de los servicios.
- MANUAL_DESPLIEGUE_LOCAL.md: procedimiento local validado.
- MANUAL_DESPLIEGUE_NUBE.md: propuesta de despliegue en la nube.

## 5. Despliegue local

Requisitos: Docker Desktop y Docker Compose.

Desde la carpeta Proyecto_Fase2_Despliegue ejecutar:

```bash
docker compose config
docker compose build
docker compose up -d
docker compose ps
```

La construcción de las dos imágenes y el funcionamiento de ambos contenedores se verificaron satisfactoriamente el 1 de diciembre de 2026.

Servicios disponibles:

- Frontend: http://localhost:8501
- API: http://localhost:8000
- Swagger: http://localhost:8000/docs
- Estado del servicio: http://localhost:8000/health

Para detener los servicios:

```bash
docker compose down
```

## 6. Endpoints de la API

| Método | Endpoint | Función |
|---|---|---|
| GET | / | Información general |
| GET | /health | Estado del servicio |
| GET | /model-info | Información del modelo |
| POST | /predict | Predicción individual |
| POST | /predict-batch | Predicción por lotes |

## 7. Funcionalidades del frontend

- Predicción individual.
- Predicción por lotes mediante CSV.
- Descarga de resultados.
- Consulta de información del modelo.
- Consulta del estado del servicio.

## 8. Validación técnica

Resultados observados durante la ejecución local:

| Indicador | Resultado |
|---|---:|
| Contenedores saludables | 2 de 2 |
| Pruebas manuales de predicción | 8 de 8 |
| Pruebas automatizadas | 45 de 45 |
| Pruebas automatizadas de API | 42 aprobadas |
| Pruebas automatizadas del modelo | 3 aprobadas |
| Pruebas automatizadas fallidas | 0 |
| Registros de validación histórica | 9039 |
| Paridad de clasificación | 100% |
| Tolerancia absoluta de puntuaciones | 1e-12 |
| Tiempo de ejecución de pytest | 3.93 segundos |

Se verificó la consistencia entre las predicciones individuales y por lotes, la validación de entradas incorrectas, los casos límite y la reproducción de las predicciones históricas.

La paridad de clasificación no equivale a una exactitud predictiva del 100%.

## 9. Alcance y limitaciones

El despliegue corresponde a un entorno académico local y controlado, con datos públicos de UCI Bank Marketing.

El modelo no está aprobado para producción.

Los scores de inferencia no deben interpretarse como probabilidades calibradas de contratación.

Se requiere validación externa independiente, evaluación adicional de riesgos, adaptación de la monitorización y un eventual piloto controlado.

El manual de nube propone Microsoft Azure mediante una máquina virtual Linux (IaaS), reutilizando Docker Compose y restringiendo el acceso mediante túneles SSH. Esta arquitectura es una propuesta técnica; no se han contratado recursos ni ejecutado el despliegue en la nube.

## 10. Documentación

- [Manual de despliegue local](MANUAL_DESPLIEGUE_LOCAL.md)
- [Manual de despliegue en la nube](MANUAL_DESPLIEGUE_NUBE.md)
- [Fuente y licencia de los datos](datos_prueba/FUENTE_Y_LICENCIA.md)
- [Configuración Docker Compose](compose.yaml)
- [Código del backend](backend/)
- [Código del frontend](frontend/)
- [Pruebas automatizadas](tests/)
- [Resultados de validación](resultados/)
- [Evidencias técnicas](evidencias/)
- [Evidencias de validación local](evidencias/validacion_local/)
- [Documentación general del proyecto](../README.md)

## 11. Conclusión

La implementación demuestra la viabilidad técnica del despliegue local del modelo candidato mediante contenedores Docker, una API de inferencia y una interfaz de usuario integrada.

El código y las evidencias técnicas se publicaron en GitHub en el commit `fdc577a`. La documentación incluye el procedimiento local validado y una propuesta de despliegue en la nube.

Los resultados permiten avanzar hacia etapas adicionales de validación y planificación, sin constituir una autorización para producción bancaria.

---

Tecmilenio - 2026

Gestión de Proyectos de Inteligencia Artificial

[Informe final de validacion y pruebas](INFORME_VALIDACION_PRUEBAS.md)
