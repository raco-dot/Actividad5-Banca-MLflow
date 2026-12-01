
import os
import pytest
import requests

API = os.getenv(
    "API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")


@pytest.fixture
def cliente():

    return {
        "age": 42,
        "job": "management",
        "marital": "married",
        "education": "tertiary",
        "default": "no",
        "balance": 2500,
        "housing": "no",
        "loan": "no",
        "contact": "cellular",
        "day": 15,
        "month": "may",
        "campaign": 1,
        "pdays": -1,
        "previous": 0,
        "poutcome": "unknown"
    }


def predecir(cliente):

    return requests.post(
        API + "/predict",
        json=cliente,
        timeout=30
    )


@pytest.mark.parametrize(
    "endpoint",
    [
        "/",
        "/health",
        "/model-info",
        "/docs",
        "/openapi.json"
    ]
)
def test_endpoints(endpoint):

    r = requests.get(
        API + endpoint,
        timeout=30
    )

    assert r.status_code == 200


def test_modelo_disponible():

    r = requests.get(
        API + "/health",
        timeout=30
    )

    assert r.status_code == 200
    assert r.json()["model_loaded"] is True


def test_umbral():

    r = requests.get(
        API + "/model-info",
        timeout=30
    )

    assert r.status_code == 200
    assert r.json()["threshold"] == 0.14


def test_prediccion_valida(cliente):

    r = predecir(cliente)

    assert r.status_code == 200

    datos = r.json()

    assert 0 <= datos["score"] <= 1

    assert datos["prediction"] in [0, 1]

    assert datos["prediction"] == int(
        datos["score"] >= datos["threshold"]
    )


@pytest.mark.parametrize(
    "campo,valor",
    [
        ("age", -5),
        ("age", 17),
        ("age", 121),
        ("age", "42"),
        ("balance", "texto"),
        ("day", 0),
        ("day", 32),
        ("campaign", 0),
        ("pdays", -2),
        ("previous", -1),
        ("job", "categoria_inexistente"),
        ("month", "mes_invalido"),
        ("housing", "tal_vez"),
        ("education", None)
    ]
)
def test_entradas_invalidas(
    cliente, campo, valor
):

    cliente[campo] = valor

    r = predecir(cliente)

    assert r.status_code == 422


@pytest.mark.parametrize(
    "campo,valor",
    [
        ("age", 18),
        ("age", 120),
        ("balance", -1000000),
        ("balance", 0),
        ("balance", 1000000),
        ("day", 1),
        ("day", 31),
        ("campaign", 10000),
        ("pdays", -1),
        ("previous", 0),
        ("job", "unknown"),
        ("education", "unknown")
    ]
)
def test_casos_extremos_validos(
    cliente, campo, valor
):

    cliente[campo] = valor

    r = predecir(cliente)

    assert r.status_code == 200
    assert 0 <= r.json()["score"] <= 1


def test_campo_ausente(cliente):

    cliente.pop("job")

    assert predecir(cliente).status_code == 422


def test_campo_adicional(cliente):

    cliente["duration"] = 500

    assert predecir(cliente).status_code == 422


def test_advertencia_fuera_rango(cliente):

    cliente["balance"] = 1000000000

    r = predecir(cliente)

    assert r.status_code == 200

    assert any(
        "balance" in aviso
        for aviso in r.json()["warnings"]
    )


def test_consistencia(cliente):

    r1 = predecir(cliente)
    r2 = predecir(cliente)

    assert r1.status_code == 200
    assert r2.status_code == 200

    assert abs(
        r1.json()["score"]
        - r2.json()["score"]
    ) <= 1e-12

    assert (
        r1.json()["prediction"]
        == r2.json()["prediction"]
    )


def test_lote_valido(cliente):

    r = requests.post(
        API + "/predict-batch",
        json={"clientes": [cliente] * 5},
        timeout=30
    )

    assert r.status_code == 200
    assert r.json()["records"] == 5
    assert len(r.json()["results"]) == 5


def test_lote_vacio():

    r = requests.post(
        API + "/predict-batch",
        json={"clientes": []},
        timeout=30
    )

    assert r.status_code == 422


def test_lote_excesivo(cliente):

    r = requests.post(
        API + "/predict-batch",
        json={"clientes": [cliente] * 1001},
        timeout=30
    )

    assert r.status_code == 422


def test_endpoint_inexistente():

    r = requests.get(
        API + "/no-existe",
        timeout=30
    )

    assert r.status_code == 404
