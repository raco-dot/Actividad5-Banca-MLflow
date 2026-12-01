# Manual de despliegue en la nube

Inteligencia Comercial Bancaria

Proyecto Final · Fase II | Universidad Tecmilenio

Gestión de Proyectos de Inteligencia Artificial

Rogelio Aco González | Docente: Luis Ariel Vázquez Piña

1 de diciembre de 2026 | Versión 1.0 | Propuesta no ejecutada

## 1. Propósito, alcance y estado

El sistema Inteligencia Comercial Bancaria estima la propensión a contratar depósitos a plazo para apoyar la priorización de contactos en un ejercicio académico. No autoriza decisiones bancarias ni sustituye el juicio humano. El modelo Random Forest v1.0.0 utiliza 15 variables, excluye duration y aplica un umbral de 0.14. El score no es una probabilidad calibrada.

Estado comprobado: dos contenedores saludables, ocho pruebas manuales con resultados esperados, 45 pruebas automatizadas aprobadas en 3.93 s y paridad de clases en 9,039 registros históricos. La publicación GitHub quedó confirmada mediante el commit fdc577a. La nube es exclusivamente una propuesta; no se han creado recursos ni ejecutado los comandos de Azure.

La estrategia separa entrenamiento offline de inferencia, conserva la versión del modelo y contempla verificación, operación y retiro, siguiendo el enfoque de ciclo de vida descrito en el Tema 16 sobre ISO/IEC 23053:2022. No se afirma certificación ni conformidad formal.

## 2. Arquitectura y elección tecnológica

Se propone nube pública Azure, modelo IaaS, para una demostración con datos públicos UCI. Una VM Linux permite reutilizar los dos Dockerfiles y compose.yaml sin migrar a servicios administrados. PaaS reduciría administración de infraestructura, pero requeriría adaptar la coordinación y red de los servicios; una nube privada o híbrida sería objeto de evaluación si se incorporaran datos bancarios confidenciales.

Flujo de comunicación propuesto:
```
Usuario autorizado -> túnel SSH -> VM Linux
                                  |
                      127.0.0.1:8501 (Streamlit)
                                  |
                       red Docker banca-network
                                  |
                       backend:8000 (FastAPI)
                                  |
                    Random Forest + configuración
```
El navegador accede a Streamlit mediante túnel cifrado. FastAPI permanece accesible por loopback y por la red interna Docker; no se abren 8000 ni 8501 a Internet. API_URL=http://backend:8000. Para acceso multiusuario futuro se requeriría un proxy HTTPS con autenticación, autorización y controles de tráfico, no incluidos en la implementación actual.

## 3. Requerimientos y preparación

Propuesta inicial, no dimensionamiento medido: VM Ubuntu 24.04 LTS x86-64, 2 vCPU, 8 GiB RAM, disco de 32 GiB o superior; sin GPU. Ajustar tras medir memoria, CPU, latencia y concurrencia. Se requiere suscripción Azure autorizada, permisos de creación de recursos, cuota regional, Git, Docker Engine y Compose V2, conexión saliente a GitHub y registros de imágenes, cliente SSH y clave pública.

En Azure Portal: crear grupo de recursos dedicado (por ejemplo rg-banca-fase2), seleccionar región autorizada y VM Ubuntu con autenticación por clave SSH; deshabilitar contraseña. Configurar NSG con entrada TCP 22 solo desde la IP pública autorizada del operador; no habilitar otros puertos. Mantener actualizaciones de seguridad, alertas de presupuesto y etiquetas de propietario y entorno. Los costos dependen de región, tamaño, disco y tiempo de uso; no se presenta cotización. Registrar IP pública, usuario Linux y recursos creados sin divulgar claves.

Instalar Docker Engine y Compose V2 mediante la guía oficial de Ubuntu (referencia al final), y Git con apt. Verificar:
```
sudo apt update
sudo apt install -y git
sudo docker version
sudo docker compose version
sudo docker info
```
No agregar usuarios al grupo docker sin evaluar sus privilegios equivalentes a root.

## 4. Despliegue reproducible en la VM

Conectar desde PowerShell (sustituir USUARIO e IP_VM por los valores reales):
```
ssh USUARIO@IP_VM
```
En la VM, obtener la versión comprobada y construir desde la raíz del proyecto (los Dockerfiles copian archivos desde ese contexto):
```
git clone https://github.com/raco-dot/Actividad5-Banca-MLflow.git
cd Actividad5-Banca-MLflow
git checkout --detach fdc577a
cd Proyecto_Fase2_Despliegue
sudo docker compose config
sudo docker compose build
sudo docker compose up -d
sudo docker compose ps
sudo docker compose images
```
Esperar ambos servicios saludables. Los Dockerfiles utilizan Python 3.13.18-slim y usuarios no root; las dependencias se instalan desde requirements.txt. El modelo se incorpora en la imagen backend. Conservar el commit, hash SHA-256 del modelo y los identificadores de imágenes; no cargar archivos joblib de origen no confiable.

Desde otra ventana PowerShell, mantener abierto el túnel:
```
ssh -N -L 8501:127.0.0.1:8501 -L 8000:127.0.0.1:8000 USUARIO@IP_VM
```
Abrir http://localhost:8501 y http://localhost:8000/docs. Si los puertos locales están ocupados por Docker Desktop, utilizar 18501 y 18000 como puertos de origen del túnel y ajustar las URLs del navegador. No detener la instalación local sin necesidad.

## 5. Verificación y criterios de aceptación

En la VM, comprobar disponibilidad y metadatos:
```
curl -fsS http://127.0.0.1:8000/health
curl -fsS http://127.0.0.1:8000/model-info
curl -fsS http://127.0.0.1:8501/_stcore/health
```
Esperar HTTP 200, modelo cargado, Random Forest, versión 1.0.0, umbral 0.14 y production_approved=false. Swagger documenta GET /, /health, /model-info y POST /predict, /predict-batch. Probar en Streamlit una predicción individual y el CSV muestra_pruebas.csv: referencia local 20 registros, 3 priorizados. Enviar edad -5, categoría inválida, campo ausente y lote vacío: esperar HTTP 422; edad 18 y saldo negativo dentro del rango: HTTP 200. El lote admite 1 a 1000 clientes.

Ejecutar desde la raíz del proyecto en la VM:
```
sudo docker run --rm --network banca-fase2_banca-network \
  -e API_URL=http://backend:8000 \
  -v "$PWD:/proyecto:ro" -w /proyecto --user root \
  banca-backend:1.0.0 sh -c \
  'pip install --no-cache-dir -r tests/requirements.txt && python -m pytest tests/ -v -s -p no:cacheprovider'
```
Criterios propuestos: 45/45 pruebas, 9,039 clases idénticas y scores con tolerancia absoluta 1e-12 (rtol=0); ambos servicios saludables; acceso externo directo bloqueado. Registrar salida, fecha, commit y entorno. Los tiempos de nube no se conocen; medirlos antes de establecer un SLA. La paridad no equivale a validación externa ni a exactitud del 100%.

## 6. Operación, seguridad y mantenimiento

Responsables propuestos: operador de infraestructura (VM, red, costos y copias), responsable ML (modelo, métricas, drift), responsable de aplicación (API, interfaz y pruebas), responsable académico (aprobación de evidencias). En un ejercicio individual pueden recaer en una persona.

Rutina operativa:
```
sudo docker compose ps
sudo docker compose logs --tail=100 backend
sudo docker compose logs --tail=100 frontend
sudo docker stats --no-stream
```
Monitorizar disponibilidad, HTTP 5xx/422, latencia p50/p95, CPU, memoria, disco y volumen de solicitudes. Proponer alertas iniciales ante caída del servicio, errores 5xx sostenidos o recursos superiores al 80%; ajustar después de una línea base. Azure Monitor puede incorporarse como servicio adicional, no configurado. Evitar registrar cuerpos de solicitudes y datos personales; revisar excepciones y limitar retención de logs. La API actual no incorpora autenticación propia ni rate limiting: mantener acceso restringido por SSH. No usar datos reales de clientes.

Ante fallo: revisar logs y estado; comprobar red, API_URL y espacio; reiniciar con sudo docker compose restart si procede. Para cambios, validar en entorno separado, conservar imágenes anteriores y commit, repetir pruebas antes de promover. Para reversión: detener servicios, recuperar commit e imágenes aprobados, reconstruir si necesario y repetir verificaciones. No actualizar el modelo automáticamente sin aprobación. Para retiro: sudo docker compose down; conservar evidencias y versiones autorizadas, eliminar VM, discos, IP y demás recursos del grupo dedicado cuando ya no sean necesarios, comprobando costos residuales.

## 7. Gestión del modelo y documentación asistida

Métricas históricas de referencia: accuracy 83.76%, precisión 38.00%, recall 61.34%, F1 46.93% y ROC-AUC 80.33%. Vigilar distribución de variables, proporción de priorizados, cambios de score y desempeño cuando existan etiquetas nuevas; evaluar sesgo por segmentos y calibración antes de cualquier piloto. No confundir los resultados históricos con rendimiento futuro. La validación externa y el piloto controlado permanecen pendientes.

Copilot se propone como apoyo para revisar la documentación, generar listas de verificación y sugerir pruebas, según Tema 16. Este manual fue elaborado con asistencia de ChatGPT; no se afirma que Copilot haya sido ejecutado. Prompt sugerido para revisión posterior: «Revisa este manual de despliegue académico de Random Forest con FastAPI, Streamlit y Docker Compose en Azure IaaS. Usa el enfoque de ciclo de vida ISO/IEC 23053:2022. Identifica riesgos, pasos no reproducibles, criterios de aceptación y retiro. Distingue evidencia local de propuesta cloud y no inventes ejecuciones». Verificar cada sugerencia contra código, documentación oficial y evidencia; no introducir secretos ni datos privados.

Trazabilidad de rúbrica: contenerización (Dockerfiles, compose.yaml y registros locales); integración (Swagger, Streamlit y pruebas API); validación (tests y resultados históricos); documentación (README, manual local, este manual y repositorio). No se asigna calificación anticipada.

## 8. Referencias y evidencias

Fuentes académicas consultadas: Universidad Tecmilenio, Gestión de proyectos de inteligencia artificial, Tema 15: Despliegue local; Tema 16: Despliegue en la nube, apartado Documentación técnica del despliegue con Copilot; Rúbrica de evaluación para proyecto fase 2, p. 1; transcripción M5 Clase 8, 2:49:08–2:51:44 (manual hipotético y evidencias locales).

Fuentes técnicas del proyecto: Proyecto_Fase2_Despliegue.zip, compose.yaml, backend/Dockerfile, frontend/Dockerfile, backend/app.py, backend/schemas.py y tests/test_modelo.py; registros de ejecución local y publicación aportados por el alumno.

Repositorio: https://github.com/raco-dot/Actividad5-Banca-MLflow/tree/main/Proyecto_Fase2_Despliegue

Referencias técnicas para consultar antes de ejecutar (no verificadas en línea durante esta elaboración):
- Azure VM Linux: https://learn.microsoft.com/azure/virtual-machines/linux/quick-create-portal
- Docker Engine Ubuntu: https://docs.docker.com/engine/install/ubuntu/
- Docker Compose: https://docs.docker.com/compose/
- Dataset Bank Marketing: https://archive.ics.uci.edu/dataset/222/bank+marketing

Nota de consistencia: el manual local del ZIP original aún indica que la validación Docker está pendiente. Los registros posteriores confirman su ejecución; se recomienda actualizar esa frase en el repositorio al incorporar este manual. No se ha modificado GitHub desde esta elaboración.
