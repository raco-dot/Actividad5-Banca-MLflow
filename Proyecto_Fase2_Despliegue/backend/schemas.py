
from typing import Literal
from pydantic import BaseModel, Field, ConfigDict


class Cliente(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        strict=True
    )

    age: int = Field(ge=18, le=120)

    job: Literal[
        "admin.", "blue-collar", "entrepreneur",
        "housemaid", "management", "retired",
        "self-employed", "services", "student",
        "technician", "unemployed", "unknown"
    ]

    marital: Literal[
        "divorced", "married", "single"
    ]

    education: Literal[
        "primary", "secondary",
        "tertiary", "unknown"
    ]

    default: Literal["yes", "no"]

    balance: int = Field(
        ge=-1000000000,
        le=1000000000
    )

    housing: Literal["yes", "no"]

    loan: Literal["yes", "no"]

    contact: Literal[
        "cellular", "telephone", "unknown"
    ]

    day: int = Field(ge=1, le=31)

    month: Literal[
        "jan", "feb", "mar", "apr",
        "may", "jun", "jul", "aug",
        "sep", "oct", "nov", "dec"
    ]

    campaign: int = Field(ge=1, le=10000)

    pdays: int = Field(ge=-1, le=36500)

    previous: int = Field(ge=0, le=10000)

    poutcome: Literal[
        "failure", "other", "success", "unknown"
    ]


class SolicitudMasiva(BaseModel):

    model_config = ConfigDict(extra="forbid")

    clientes: list[Cliente] = Field(
        min_length=1,
        max_length=1000
    )
