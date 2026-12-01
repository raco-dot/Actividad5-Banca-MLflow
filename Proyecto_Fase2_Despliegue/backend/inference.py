
from pathlib import Path
import hashlib
import json
import joblib
import pandas as pd
import numpy as np
import time

BASE = Path(__file__).resolve().parent.parent
MODELOS = BASE / "modelos"


class MotorInferencia:

    def __init__(self):

        self.config = json.loads(
            (MODELOS / "model_config.json")
            .read_text(encoding="utf-8")
        )

        self.metadata = json.loads(
            (MODELOS / "model_metadata.json")
            .read_text(encoding="utf-8")
        )

        self.schema = json.loads(
            (MODELOS / "feature_schema.json")
            .read_text(encoding="utf-8")
        )

        ruta = MODELOS / self.config["model_file"]

        hash_actual = hashlib.sha256(
            ruta.read_bytes()
        ).hexdigest()

        if hash_actual != self.config["sha256"]:
            raise RuntimeError(
                "Error de integridad del modelo"
            )

        self.modelo = joblib.load(ruta)

        self.threshold = float(
            self.config["threshold"]
        )

        self.features = self.config["features"]

        if list(self.modelo.feature_names_in_) != self.features:
            raise RuntimeError(
                "Esquema incompatible con el modelo"
            )

        self.indice_positivo = list(
            self.modelo.classes_
        ).index(self.config["positive_class"])

    def predecir(self, registros):

        inicio = time.perf_counter()

        df = pd.DataFrame(
            registros,
            columns=self.features
        )

        scores = self.modelo.predict_proba(
            df
        )[:, self.indice_positivo]

        if not np.isfinite(scores).all():
            raise RuntimeError(
                "Puntuaciones predictivas no validas"
            )

        predicciones = (
            scores >= self.threshold
        ).astype(int)

        resultados = []

        for registro, score, pred in zip(
            registros, scores, predicciones
        ):

            advertencias = []

            for variable, valor in registro.items():

                regla = self.schema[variable]

                if regla["type"] == "integer":

                    if not (
                        regla["observed_min"]
                        <= valor
                        <= regla["observed_max"]
                    ):
                        advertencias.append(
                            f"{variable}: fuera del rango historico"
                        )

            resultados.append({
                "score": float(score),
                "threshold": self.threshold,
                "prediction": int(pred),
                "recommendation": (
                    "Priorizar contacto"
                    if pred == 1
                    else "No priorizar contacto"
                ),
                "warnings": advertencias
            })

        latencia = (
            time.perf_counter() - inicio
        ) * 1000

        return resultados, latencia
