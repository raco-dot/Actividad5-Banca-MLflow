
import os
import json
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
import requests

BASE = Path(__file__).resolve().parent.parent

API = os.getenv(
    "API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")


def test_integridad_modelo():

    config = json.loads(
        (BASE / "modelos" / "model_config.json")
        .read_text(encoding="utf-8")
    )

    ruta = BASE / "modelos" / config["model_file"]

    hash_actual = hashlib.sha256(
        ruta.read_bytes()
    ).hexdigest()

    assert hash_actual == config["sha256"]


def test_configuracion_modelo():

    config = json.loads(
        (BASE / "modelos" / "model_config.json")
        .read_text(encoding="utf-8")
    )

    assert config["threshold"] == 0.14
    assert len(config["features"]) == 15
    assert "duration" not in config["features"]


def test_paridad_historica():

    config = json.loads(
        (BASE / "modelos" / "model_config.json")
        .read_text(encoding="utf-8")
    )

    datos = pd.read_csv(
        BASE / "datos_prueba"
        / "validacion_historica.csv",
        float_precision="round_trip"
    )

    registros = json.loads(
        datos[config["features"]].to_json(
            orient="records"
        )
    )

    scores = []
    predicciones = []

    for i in range(0, len(registros), 500):

        r = requests.post(
            API + "/predict-batch",
            json={
                "clientes": registros[i:i+500]
            },
            timeout=60
        )

        assert r.status_code == 200, r.text

        for resultado in r.json()["results"]:

            scores.append(resultado["score"])

            predicciones.append(
                resultado["prediction"]
            )

    assert len(scores) == 9039

    assert np.allclose(
        scores,
        datos["score_esperado"],
        rtol=0,
        atol=1e-12
    )

    assert np.array_equal(
        predicciones,
        datos["prediccion_esperada"]
    )

    print(
        "Paridad historica: 9039 registros, "
        "100% de coincidencia"
    )
