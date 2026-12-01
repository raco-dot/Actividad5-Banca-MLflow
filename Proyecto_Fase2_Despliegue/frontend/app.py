
import os
import time
import requests
import pandas as pd
import streamlit as st

API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")

st.set_page_config(
    page_title="Inteligencia Comercial Bancaria",
    page_icon="🏦",
    layout="wide"
)

st.title("Inteligencia Comercial Bancaria")

st.caption(
    "Proyecto Fase II | Tecmilenio | "
    "Prediccion de contratacion de depositos"
)

st.sidebar.title("Menu de navegacion")

pagina = st.sidebar.radio(
    "Selecciona una funcionalidad",
    [
        "Prediccion individual",
        "Prediccion masiva",
        "Informacion del modelo",
        "Estado del servicio"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Proyecto academico")
st.sidebar.caption("Dataset publico UCI Bank Marketing")
st.sidebar.caption("Modelo no aprobado para produccion")


def consultar_api(endpoint, datos=None):

    try:

        if datos is None:

            respuesta = requests.get(
                API_URL + endpoint,
                timeout=30
            )

        else:

            respuesta = requests.post(
                API_URL + endpoint,
                json=datos,
                timeout=60
            )

        if respuesta.status_code != 200:

            st.error(
                f"Error HTTP {respuesta.status_code}"
            )

            st.write(respuesta.text)
            return None

        return respuesta.json()

    except requests.RequestException as error:

        st.error(
            "No fue posible conectar con el backend."
        )

        st.caption(str(error))
        return None


# MODULO 1 - PREDICCION INDIVIDUAL

if pagina == "Prediccion individual":

    st.header("Prediccion individual")

    st.write(
        "Introduce las caracteristicas del cliente "
        "y consulta su puntuacion predictiva."
    )

    with st.form("formulario_cliente"):

        st.subheader("Datos personales")

        c1, c2, c3 = st.columns(3)

        with c1:

            age = st.number_input(
                "Edad",
                min_value=18,
                max_value=120,
                value=42,
                step=1
            )

            job = st.selectbox(
                "Ocupacion",
                [
                    "admin.", "blue-collar",
                    "entrepreneur", "housemaid",
                    "management", "retired",
                    "self-employed", "services",
                    "student", "technician",
                    "unemployed", "unknown"
                ],
                index=4
            )

        with c2:

            marital = st.selectbox(
                "Estado civil",
                ["married", "single", "divorced"]
            )

            education = st.selectbox(
                "Educacion",
                [
                    "primary", "secondary",
                    "tertiary", "unknown"
                ],
                index=2
            )

        with c3:

            default = st.selectbox(
                "Incumplimiento crediticio",
                ["no", "yes"]
            )

        st.divider()
        st.subheader("Informacion financiera")

        c1, c2, c3 = st.columns(3)

        with c1:

            balance = st.number_input(
                "Saldo del cliente",
                min_value=-1000000000,
                max_value=1000000000,
                value=2500,
                step=100
            )

        with c2:

            housing = st.selectbox(
                "Credito hipotecario",
                ["no", "yes"]
            )

        with c3:

            loan = st.selectbox(
                "Prestamo personal",
                ["no", "yes"]
            )

        st.divider()
        st.subheader("Informacion del contacto")

        c1, c2, c3 = st.columns(3)

        with c1:

            contact = st.selectbox(
                "Canal de contacto",
                [
                    "cellular",
                    "telephone",
                    "unknown"
                ]
            )

        with c2:

            day = st.number_input(
                "Dia del mes",
                min_value=1,
                max_value=31,
                value=15,
                step=1
            )

        with c3:

            month = st.selectbox(
                "Mes",
                [
                    "jan", "feb", "mar", "apr",
                    "may", "jun", "jul", "aug",
                    "sep", "oct", "nov", "dec"
                ],
                index=4
            )

        st.divider()
        st.subheader("Historial de campanas")

        c1, c2, c3, c4 = st.columns(4)

        with c1:

            campaign = st.number_input(
                "Contactos de la campana",
                min_value=1,
                max_value=10000,
                value=1,
                step=1
            )

        with c2:

            pdays = st.number_input(
                "Dias desde contacto previo",
                min_value=-1,
                max_value=36500,
                value=-1,
                step=1,
                help="-1 indica ausencia de contacto previo"
            )

        with c3:

            previous = st.number_input(
                "Contactos anteriores",
                min_value=0,
                max_value=10000,
                value=0,
                step=1
            )

        with c4:

            poutcome = st.selectbox(
                "Resultado de campana anterior",
                [
                    "unknown",
                    "failure",
                    "other",
                    "success"
                ]
            )

        enviar = st.form_submit_button(
            "Generar prediccion",
            type="primary"
        )

    if enviar:

        cliente = {
            "age": int(age),
            "job": job,
            "marital": marital,
            "education": education,
            "default": default,
            "balance": int(balance),
            "housing": housing,
            "loan": loan,
            "contact": contact,
            "day": int(day),
            "month": month,
            "campaign": int(campaign),
            "pdays": int(pdays),
            "previous": int(previous),
            "poutcome": poutcome
        }

        with st.spinner("Consultando el modelo..."):

            resultado = consultar_api(
                "/predict",
                cliente
            )

        if resultado is not None:

            st.divider()
            st.subheader("Resultado de la prediccion")

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Puntuacion predictiva",
                f"{resultado['score']:.2%}"
            )

            c2.metric(
                "Umbral de decision",
                f"{resultado['threshold']:.2%}"
            )

            c3.metric(
                "Latencia de inferencia",
                f"{resultado['latency_ms']:.2f} ms"
            )

            st.progress(
                float(resultado["score"])
            )

            if resultado["prediction"] == 1:

                st.success(
                    "Recomendacion: priorizar "
                    "contacto comercial"
                )

            else:

                st.info(
                    "Recomendacion: no priorizar "
                    "contacto comercial"
                )

            for aviso in resultado.get(
                "warnings", []
            ):

                st.warning(aviso)

            st.caption(
                "La puntuacion no garantiza una "
                "contratacion futura y no ha sido "
                "validada como probabilidad calibrada."
            )

            with st.expander(
                "Consultar respuesta JSON de la API"
            ):

                st.json(resultado)


# MODULO 2 - PREDICCION MASIVA

elif pagina == "Prediccion masiva":

    st.header("Prediccion masiva")

    st.write(
        "Carga un archivo CSV con las variables "
        "requeridas por el modelo."
    )

    info = consultar_api("/model-info")

    if info is not None:

        variables = info["features"]

        plantilla = pd.DataFrame(
            columns=variables
        )

        st.download_button(
            "Descargar plantilla CSV",
            plantilla.to_csv(index=False),
            "plantilla_clientes.csv",
            "text/csv"
        )

        archivo = st.file_uploader(
            "Selecciona un archivo CSV",
            type=["csv"]
        )

        if archivo is not None:

            try:

                datos = pd.read_csv(archivo)

                st.write(
                    "Registros cargados:",
                    len(datos)
                )

                st.dataframe(
                    datos.head(10),
                    width="stretch"
                )

                faltantes = [
                    v for v in variables
                    if v not in datos.columns
                ]

                if faltantes:

                    st.error(
                        f"Columnas faltantes: {faltantes}"
                    )

                elif datos.empty:

                    st.error("El archivo esta vacio.")

                elif len(datos) > 10000:

                    st.error(
                        "Maximo 10,000 registros."
                    )

                elif datos[variables].isna().any().any():

                    st.error(
                        "Existen valores ausentes."
                    )

                elif st.button(
                    "Procesar clientes",
                    type="primary"
                ):

                    import json

                    registros = json.loads(
                        datos[variables].to_json(
                            orient="records"
                        )
                    )

                    resultados = []
                    progreso = st.progress(0)

                    for i in range(
                        0, len(registros), 500
                    ):

                        lote = registros[i:i+500]

                        respuesta = consultar_api(
                            "/predict-batch",
                            {"clientes": lote}
                        )

                        if respuesta is None:
                            break

                        resultados.extend(
                            respuesta["results"]
                        )

                        progreso.progress(
                            len(resultados)
                            / len(registros)
                        )

                    if len(resultados) == len(datos):

                        salida = datos.copy()

                        salida["score"] = [
                            r["score"]
                            for r in resultados
                        ]

                        salida["prediccion"] = [
                            r["prediction"]
                            for r in resultados
                        ]

                        salida["recomendacion"] = [
                            r["recommendation"]
                            for r in resultados
                        ]

                        salida["advertencias"] = [
                            "; ".join(r["warnings"])
                            for r in resultados
                        ]

                        seleccionados = int(
                            salida["prediccion"].sum()
                        )

                        c1, c2, c3 = st.columns(3)

                        c1.metric(
                            "Clientes evaluados",
                            len(salida)
                        )

                        c2.metric(
                            "Clientes priorizados",
                            seleccionados
                        )

                        c3.metric(
                            "Proporcion priorizada",
                            f"{seleccionados/len(salida):.2%}"
                        )

                        st.dataframe(
                            salida.sort_values(
                                "score",
                                ascending=False
                            ),
                            width="stretch"
                        )

                        st.download_button(
                            "Descargar resultados",
                            salida.to_csv(index=False),
                            "predicciones_clientes.csv",
                            "text/csv"
                        )

                    else:

                        st.error(
                            "Procesamiento incompleto. "
                            "No se generaron resultados finales."
                        )

            except Exception as error:

                st.error(
                    f"Error al procesar el archivo: {error}"
                )


# MODULO 3 - INFORMACION DEL MODELO

elif pagina == "Informacion del modelo":

    st.header("Informacion del modelo")

    info = consultar_api("/model-info")

    if info is not None:

        c1, c2, c3 = st.columns(3)

        c1.metric("Modelo", info["model"])
        c2.metric("Version", info["version"])
        c3.metric("Umbral", info["threshold"])

        st.subheader("Metricas historicas")

        columnas = st.columns(5)

        for columna, clave, etiqueta in zip(
            columnas,
            [
                "accuracy",
                "precision",
                "recall",
                "f1",
                "roc_auc"
            ],
            [
                "Accuracy",
                "Precision",
                "Recall",
                "F1-score",
                "ROC-AUC"
            ]
        ):

            columna.metric(
                etiqueta,
                f"{info['metrics'][clave]:.2%}"
            )

        st.bar_chart(
            pd.Series(info["metrics"])
        )

        st.subheader("Variables predictoras")

        st.dataframe(
            pd.DataFrame({
                "Variable": info["features"]
            }),
            width="stretch"
        )

        st.warning(
            "Modelo candidato academico. "
            "Validacion externa y piloto controlado "
            "pendientes. No aprobado para produccion."
        )


# MODULO 4 - ESTADO DEL SERVICIO

elif pagina == "Estado del servicio":

    st.header("Estado del servicio")

    st.write(
        "Comprobacion de la comunicacion "
        "entre frontend y backend."
    )

    inicio = time.perf_counter()

    estado = consultar_api("/health")

    latencia = (
        time.perf_counter() - inicio
    ) * 1000

    if estado is not None:

        st.success(
            "Backend disponible y modelo cargado."
        )

        c1, c2 = st.columns(2)

        c1.metric(
            "Estado",
            estado["status"]
        )

        c2.metric(
            "Tiempo de respuesta HTTP",
            f"{latencia:.2f} ms"
        )

        st.json(estado)

        st.caption(
            "Medicion puntual. No representa "
            "disponibilidad historica."
        )

    st.write("Direccion del backend:", API_URL)

    st.button("Actualizar estado")


st.divider()

st.caption(
    "Tecmilenio | Gestion de Proyectos de "
    "Inteligencia Artificial | 2026"
)
