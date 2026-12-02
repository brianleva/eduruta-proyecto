"""Modelo de dominio: dataclasses inmutables (paradigma multiparadigma / OO)."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping, Tuple

# ---- Constantes académicas (reglas de negocio) ----
APROBADO = 13.0            # nota mínima aprobatoria (escala 0-20)
ASISTENCIA_MINIMA = 75.0   # porcentaje mínimo de asistencia


@dataclass(frozen=True)
class Estudiante:
    """Persona matriculada en al menos un curso."""
    codigo: str
    nombre: str
    trabaja: bool = False
    beca: bool = False
    estilo: str = "visual"          # visual | auditivo | kinestesico


@dataclass(frozen=True)
class Curso:
    """Asignatura con créditos, prerrequisitos y temas asociados."""
    codigo: str
    nombre: str
    creditos: int
    prerrequisitos: Tuple[str, ...] = ()
    temas: Tuple[str, ...] = ()


@dataclass(frozen=True)
class Tema:
    """Tema académico con su umbral de dominio esperado (0-100)."""
    codigo: str
    nombre: str
    umbral: float


@dataclass(frozen=True)
class Recurso:
    """Material de refuerzo asociado a un tema."""
    codigo: str
    tema: str
    nombre: str
    tipo: str                        # video | lectura | practica


@dataclass(frozen=True)
class Matricula:
    """Vincula a un estudiante con un curso y sus indicadores académicos."""
    estudiante: str
    curso: str
    nota: float                              # 0-20
    asistencia: float                        # %
    horas_estudio: float                     # horas/semana
    dominio: Mapping[str, float] = field(default_factory=dict)  # tema -> 0-100