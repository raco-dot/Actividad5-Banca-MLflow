# Informe de validación y pruebas


Proyecto final · Fase II — Despliegue


Universidad Tecmilenio
Materia: Gestión de Proyectos de Inteligencia Artificial
Alumno: Rogelio Aco González
Docente: Luis Ariel Vázquez Piña
Fecha: 1 de diciembre de 2026
Versión: 1.0


Alcance: entorno local académico. Modelo candidato Random Forest, versión 1.0.0.


Repositorio: https://github.com/raco-dot/Actividad5-Banca-MLflow/tree/main/Proyecto_Fase2_Despliegue


Contenido: resumen y metodología; despliegue e integración; pruebas manuales y automatizadas; paridad y métricas; riesgos, conclusiones y trazabilidad.


## 1. Resumen ejecutivo y alcance


Se validó el despliegue local de un servicio de inferencia para priorizar contactos comerciales relacionados con depósitos a plazo. El modelo candidato procede de la Actividad 6 y utiliza exclusivamente datos públicos de Bank Marketing (UCI). No se emplearon datos privados de una institución financiera.


| Indicador | Resultado observado |

| --- | --- |

| Imágenes construidas / contenedores saludables | 2/2 y 2/2 |

| Pruebas manuales de predicción | 8/8 satisfactorias |

| Pruebas automatizadas locales | 45/45; 0 fallos; 3.93 s |

| Paridad histórica | 9,039 registros; 100% de clases coincidentes |

| Interfaz por lotes | 20 registros; 3 priorizados (15%) |



El objetivo es verificar la reproducibilidad técnica, el contrato de entrada, la integración HTTP y la conservación de las predicciones de referencia. No se pretende demostrar eficacia comercial futura ni aprobar el modelo para producción.


## 2. Metodología y aceptación


| Dimensión | Criterio de aceptación |

| --- | --- |

| Docker | Construcción correcta y ambos servicios saludables |

| Integración | Respuestas HTTP esperadas y predicciones accesibles desde la interfaz |

| Entradas | Aceptar valores válidos y rechazar entradas inválidas con 422 |

| Modelo | SHA-256 y configuración correctos; clases idénticas y scores con tolerancia absoluta 1e-12 |

| Trazabilidad | Código, configuración, resultados y manuales versionados |



Los criterios sintetizan las comprobaciones del código de pruebas y la rúbrica; no constituyen un protocolo preregistrado independiente.


## 3. Arquitectura y despliegue local


Windows 10, PowerShell y Docker Desktop. Backend FastAPI (banca-backend:1.0.0), frontend Streamlit (banca-frontend:1.0.0), Python 3.13.18 en el entorno de pruebas y red bridge banca-network. Compose inicia el frontend después de que el backend esté saludable. Los puertos 8000 y 8501 se publican exclusivamente en 127.0.0.1.


Flujo: navegador → Streamlit (localhost:8501) → FastAPI (http://backend:8000) → validación de esquema → Random Forest → score, clase y recomendación. Swagger permite comprobar directamente la API en localhost:8000/docs.


| Operación | Resultado |

| --- | --- |

| docker run hello-world | Motor operativo |

| docker compose config | Configuración válida |

| docker compose build | Dos imágenes construidas (~111 s) |

| docker compose up -d | Servicios iniciados |

| docker compose ps | Dos contenedores saludables |



## 4. Integración de la API


![Figura 1. Cinco endpoints de negocio y servicio, capturados en Swagger.](evidencias/validacion_local/02_FastAPI/Swagger_Endpoints.png)


GET /, /health y /model-info; POST /predict y /predict-batch. Las rutas auxiliares /docs y /openapi.json también se comprobaron mediante pytest.


## 5. Validación de la interfaz


La predicción individual del cliente de referencia produjo un score de 0.2151136241, superior al umbral 0.14, y clase 1 (priorizar contacto). La interfaz permitió consultar el estado y los metadatos del modelo, cargar un CSV y descargar las predicciones.


![Figura 2. Resultado observado del procesamiento de 20 clientes.](evidencias/validacion_local/03_Streamlit/Prediccion_Lotes.png)


Comprobación documental adicional del CSV descargado: 20 filas, 3 positivas, 20/20 clases coincidentes con la referencia y diferencia absoluta máxima de scores de 0.00e+00. Esta comparación se realizó sobre el archivo existente, sin ejecutar nuevamente el servicio.


![Figura 3. Metadatos y métricas históricas mostrados por Streamlit.](evidencias/validacion_local/03_Streamlit/Metricas_Modelo.png)


## 6. Pruebas manuales de predicción


Se utilizó un cliente base de 42 años, ocupación management, estado married, educación tertiary, saldo 2500, sin default, housing ni loan, contacto cellular, día 15, mes may, campaign=1, pdays=-1, previous=0 y poutcome=unknown. Los casos individuales modifican únicamente el campo indicado.


| ID / caso | Esperado | Observado |

| --- | --- | --- |

| M01 Cliente base | 200; clase coherente | 200; 0.215114; clase 1 |

| M02 Edad -5 | 422 | 422; mínimo 18 |

| M03 Edad 18 | 200 | 200; 0.339178; clase 1 |

| M04 Job inventado | 422 | 422; categoría inválida |

| M05 Sin balance | 422 | 422; campo requerido |

| M06 Saldo -1500 | 200 | 200; 0.117646; clase 0 |

| M07 Lote M01 y M06 | 200; dos resultados | 200; clases 1 y 0; scores iguales |

| M08 Lote vacío | 422 | 422; mínimo un cliente |



Resultado: ocho casos satisfactorios según el registro de la sesión. HTTP 422 es un rechazo esperado y no un fallo del servicio. La aceptación de un saldo negativo evita descartar automáticamente un valor permitido por el contrato.


Las latencias observadas de M01, M03, M06 y M07 fueron 28.897, 30.593, 28.822 y 28.398 ms, respectivamente. Son observaciones puntuales, no una prueba de carga ni un compromiso de nivel de servicio.


La evidencia gráfica disponible no contiene una captura directa individual para cada caso; la matriz consolida las observaciones de la sesión. La suite automatizada proporciona comprobaciones complementarias.


## 7. Pruebas automatizadas


Pytest 8.4.2 ejecutó 42 pruebas de API y tres del modelo mediante HTTP real. La ejecución local se realizó en un contenedor temporal conectado a la red del backend, con el proyecto montado en modo de solo lectura.


| Grupo | Cantidad | Comprobación |

| --- | --- | --- |

| Rutas GET | 5 | HTTP 200 |

| Disponibilidad, umbral, predicción | 3 | Modelo cargado, 0.14 y regla de decisión |

| Entradas inválidas | 14 | HTTP 422 |

| Extremos válidos | 12 | HTTP 200 y score en [0,1] |

| Campos ausente y adicional | 2 | HTTP 422 |

| Advertencia y consistencia | 2 | Aviso y repetibilidad |

| Lotes válido, vacío y excesivo | 3 | 200 / 422 / 422 |

| Ruta inexistente | 1 | HTTP 404 |

| Integridad, configuración y paridad | 3 | SHA-256, esquema y referencia |

| Total | 45 | 45 aprobadas; 0 fallos |



Casos inválidos: edades -5, 17, 121 y texto "42"; saldo textual; días 0 y 32; campaign=0; pdays=-2; previous=-1; categorías inválidas de job, month y housing; education nula.


Extremos válidos: edades 18 y 120; saldos -1,000,000, 0 y 1,000,000; días 1 y 31; campaign=10,000; pdays=-1; previous=0; job y education unknown. Se verificó además advertencia para saldo 1,000,000,000 y rechazo de lote de 1,001 registros.


El campo adicional duration se rechaza para preservar el esquema de 15 variables. La prueba de campo ausente automatizada elimina job; la manual elimina balance.


## 8. Resultados y reproducibilidad


| Entorno | Resultado | Tiempo |

| --- | --- | --- |

| Google Colab (registro original) | 45/45 | 2.76 s |

| Docker local (1 dic. 2026) | 45/45 | 3.93 s |



Los resultados CSV/XML originales pertenecen a Colab; el registro de PowerShell documenta la ejecución posterior local. No se atribuyen los archivos originales a Docker.


[Evidencia de ejecución local](evidencias/validacion_local/05_Pruebas_Automatizadas/Pytest_Docker_Local.png)


Comando reproducible desde la carpeta del proyecto (PowerShell):


docker run --rm --network banca-fase2_banca-network -e API_URL=http://backend:8000 -v "${PWD}:/proyecto:ro" -w /proyecto --user root banca-backend:1.0.0 sh -c "pip install --no-cache-dir -r tests/requirements.txt && python -m pytest tests/ -v -s -p no:cacheprovider"


El aviso de pip por ejecución como root corresponde al contenedor temporal; no se observó fallo de instalación ni de pruebas. El tiempo de pytest excluye la instalación de dependencias.


## 9. Paridad histórica


La prueba envía 9,039 registros a /predict-batch en bloques de hasta 500. Verifica HTTP 200, número de scores, np.allclose con rtol=0 y atol=1e-12, y coincidencia exacta de las clases. La ejecución aprobada demuestra paridad con las referencias almacenadas, no exactitud predictiva del 100%.


## 10. Desempeño histórico y objetivos SMART


| Métrica | Resultado | Meta | Evaluación |

| --- | --- | --- | --- |

| Accuracy | 83.76% | — | Descriptiva |

| Precision | 38.00% | ≥30% | Cumple puntual |

| Recall | 61.34% | ≥60% | Cumple puntual |

| F1 | 46.93% | ≥40% | Cumple puntual |

| ROC-AUC | 80.33% | — | Descriptiva |



El archivo resultados/verificacion_metricas.csv registra coincidencia con las métricas redondeadas de la Actividad 6. La precisión indica que una parte considerable de los contactos priorizados no corresponde a contrataciones históricas. El recall implica que todavía se omiten oportunidades.


| Métrica | IC 95% histórico |

| --- | --- |

| Precision | 35.78%–40.28% |

| Recall | 58.46%–64.14% |

| F1 | 44.67%–49.15% |



El intervalo del recall incluye valores inferiores a la meta. El cumplimiento puntual no elimina la incertidumbre ni justifica aprobación productiva. Los scores no son probabilidades calibradas.


## 11. Riesgos y acciones pendientes


| Riesgo / limitación | Acción recomendada |

| --- | --- |

| Reutilización de datos históricos y sobreajuste | Validación externa independiente |

| Incertidumbre de recall y calibración | Evaluar intervalos y calibración en datos nuevos |

| Carga, seguridad y disponibilidad no evaluadas exhaustivamente | Pruebas de estrés, seguridad y recuperación |

| Monitorización previa basada en regresión logística | Adaptar a Random Forest y establecer alertas |

| Impacto comercial no causal | Piloto controlado con supervisión |

| Azure no ejecutado | Aplicar manual y validar en entorno autorizado |



## 12. Conclusiones y correspondencia con la rúbrica


La evidencia respalda la viabilidad técnica del despliegue local: dos contenedores saludables, comunicación entre frontend y backend, rechazo controlado de entradas inválidas y reproducción de las predicciones históricas. Las 45 pruebas automatizadas y ocho manuales se superaron según los registros disponibles.


| Criterio (25 puntos cada uno) | Evidencia de cumplimiento |

| --- | --- |

| Contenerización y despliegue | Dockerfiles, Compose, registro Docker, manual local |

| Integración técnica | Swagger, Streamlit, CSV descargado y pruebas HTTP |

| Pruebas y validación | Matriz manual, suite pytest, paridad y análisis de métricas |

| Documentación y repositorio | README, CHANGELOG, manuales, commits y este informe |



La matriz es una autoevaluación documental, no una calificación oficial. El modelo permanece como candidato académico, sin autorización de producción. El despliegue en Azure es una propuesta documentada, no una ejecución realizada.


## 13. Referencias y trazabilidad


Repositorio: https://github.com/raco-dot/Actividad5-Banca-MLflow
Commit fdc577a: implementación y evidencias.
Commit b3735dd: manuales y actualización documental.


Fuentes consultadas: Rubrica_ProyectoFaseII.pdf; transcripción de clase 8, segmento 2:49:08; README general y de Fase II; Proyecto_Fase2_Despliegue.zip (tests/test_api.py, tests/test_modelo.py, compose.yaml, resultados/verificacion_metricas.csv, resumen_pytest.json y pytest_ejecucion.txt); Texto pegado(1).txt (ejecución local); evidencias faseII.docx y capturas extraídas; predicciones_clientes.csv.


Datos: UCI Bank Marketing, https://archive.ics.uci.edu/dataset/222/bank+marketing. Consultar datos_prueba/FUENTE_Y_LICENCIA.md del repositorio.


Anexos disponibles en el repositorio: evidencias/validacion_local/, resultados/, tests/, MANUAL_DESPLIEGUE_LOCAL.md y MANUAL_DESPLIEGUE_NUBE.md. Los enlaces y commits se basan en los registros de publicación aportados; no se realizó una nueva inspección remota.
