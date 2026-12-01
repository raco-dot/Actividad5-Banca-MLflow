
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from backend.schemas import Cliente, SolicitudMasiva
from backend.inference import MotorInferencia
import logging

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app):

    app.state.motor = MotorInferencia()

    yield


app = FastAPI(
    title="Inteligencia Comercial Bancaria",
    description=(
        "Servicio academico de prediccion "
        "de contratacion de depositos a plazo"
    ),
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/")
def inicio():

    return {
        "service": "Bank Marketing Prediction API",
        "version": "1.0.0",
        "documentation": "/docs"
    }


@app.get("/health")
def health():

    return {
        "status": "healthy",
        "model_loaded": True,
        "model": app.state.motor.config["model_name"]
    }


@app.get("/model-info")
def model_info():

    motor = app.state.motor

    return {
        "model": motor.config["model_name"],
        "version": motor.config["model_version"],
        "threshold": motor.threshold,
        "features": motor.features,
        "metrics": motor.metadata["metrics"],
        "production_approved": False
    }


@app.post("/predict")
def predict(cliente: Cliente):

    try:

        resultados, latencia = (
            app.state.motor.predecir(
                [cliente.model_dump()]
            )
        )

        return {
            "model": "Random Forest",
            **resultados[0],
            "latency_ms": round(latencia, 3)
        }

    except Exception:

        logger.exception("Error de inferencia")

        raise HTTPException(
            status_code=500,
            detail="Error interno de inferencia"
        )


@app.post("/predict-batch")
def predict_batch(solicitud: SolicitudMasiva):

    try:

        registros = [
            cliente.model_dump()
            for cliente in solicitud.clientes
        ]

        resultados, latencia = (
            app.state.motor.predecir(registros)
        )

        return {
            "records": len(resultados),
            "positive_predictions": sum(
                r["prediction"]
                for r in resultados
            ),
            "latency_ms": round(latencia, 3),
            "results": resultados
        }

    except Exception:

        logger.exception("Error de inferencia masiva")

        raise HTTPException(
            status_code=500,
            detail="Error interno de inferencia masiva"
        )
