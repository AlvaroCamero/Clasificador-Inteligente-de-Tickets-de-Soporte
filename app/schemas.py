from typing import Literal
from pydantic import BaseModel, Field, field_validator


class TicketEntrada(BaseModel):
    piso: Literal["A", "B", "C", "D", "E"] = Field(..., description="Piso del edificio (A hasta E)")
    apartamento: int = Field(..., ge=1, le=9, description="Número de apartamento (1 hasta 9)")
    falla: str = Field(..., min_length=3, max_length=50, description="Categoría reportada por el vecino")
    descripcion: str = Field(..., min_length=10, max_length=500, description="Descripción detallada de la falla")

    @field_validator("piso", mode="before")
    @classmethod
    def normalizar_piso(cls, valor):
        if isinstance(valor, str):
            return valor.strip().upper()
        return valor


class ClasificacionIA(BaseModel):
    categoria_oficial: Literal["Plomería", "Electricidad", "Infraestructura", "Administración", "Otro"]
    prioridad: Literal["Nula", "Baja", "Media", "Alta", "Crítica"]
    area_asignada: str = Field(..., description="Equipo o técnico encargado (ej. Plomero de guardia, Electricista)")
    resumen_tecnico: str = Field(..., description="Resumen claro en una oración para el técnico")
    accion_inmediata: str = Field(..., description="Recomendación de seguridad o primer paso a seguir")