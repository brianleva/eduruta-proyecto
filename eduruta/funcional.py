"""Paradigma FUNCIONAL: funciones puras, composición, orden superior, inmutabilidad.

Ninguna función de este módulo modifica sus argumentos ni usa estado global.
"""
from __future__ import annotations

from functools import reduce
from typing import Callable, Iterable, Mapping, Tuple

from .modelo import APROBADO, ASISTENCIA_MINIMA, Matricula

# ==========================================
# 1. Utilidades de orden superior (Funcional puro)
# ==========================================
def componer(*fns: Callable) -> Callable:
    """Composición left-to-right: componer(f, g)(x) == g(f(x))."""
    def compuesta(x):
        return reduce(lambda acc, f: f(acc), fns, x)
    return compuesta


def mapear(fn: Callable, datos: Iterable) -> Tuple:
    """Aplica una función a cada elemento (como map)."""
    return tuple(map(fn, datos))


def filtrar(pred: Callable, datos: Iterable) -> Tuple:
    """Filtra elementos que cumplan una condición (como filter)."""
    return tuple(filter(pred, datos))


def agrupar_por(clave: Callable, datos: Iterable) -> Mapping:
    """Agrupa sin mutar la entrada (devuelve un dict nuevo con tuplas)."""
    datos = tuple(datos)
    claves = tuple(dict.fromkeys(clave(d) for d in datos))
    return {k: tuple(d for d in datos if clave(d) == k) for k in claves}


def ordenar_por(clave: Callable, datos: Iterable, descendente: bool = False) -> Tuple:
    """Ordena una colección sin modificar la original."""
    return tuple(sorted(datos, key=clave, reverse=descendente))


def promedio(valores: Iterable[float]) -> float:
    """Calcula el promedio de una lista de números."""
    vals = tuple(valores)
    return round(sum(vals) / len(vals), 2) if vals else 0.0


# ==========================================
# 2. Cálculo del riesgo (Funciones puras)
# ==========================================
TECHO_HORAS = 20.0  # Límite superior de horas de estudio para normalizar
PESOS = {"nota": 0.5, "asistencia": 0.3, "estudio": 0.2}
UMBRAL_ALTO, UMBRAL_MEDIO = 0.60, 0.40


def acotar(x: float, lo: float, hi: float) -> float:
    """Restringe un valor entre un mínimo y un máximo."""
    return max(lo, min(hi, x))


def normalizar_nota(nota: float) -> float:
    """Convierte la nota (0-20) a un rango de 0 a 1."""
    return acotar(nota, 0.0, 20.0) / 20.0


def normalizar_asistencia(pct: float) -> float:
    """Convierte la asistencia (0-100) a un rango de 0 a 1."""
    return acotar(pct, 0.0, 100.0) / 100.0


def normalizar_horas(horas: float) -> float:
    """Convierte las horas de estudio a un rango de 0 a 1."""
    return acotar(horas, 0.0, TECHO_HORAS) / TECHO_HORAS


def puntaje_riesgo(m: Matricula) -> float:
    """Calcula el riesgo ponderado en [0, 1]. (1 = riesgo máximo)."""
    f_nota = 1.0 - normalizar_nota(m.nota)
    f_asistencia = 1.0 - normalizar_asistencia(m.asistencia)
    f_estudio = 1.0 - normalizar_horas(m.horas_estudio)
    
    return round(
        PESOS["nota"] * f_nota +
        PESOS["asistencia"] * f_asistencia +
        PESOS["estudio"] * f_estudio,
        4,
    )


def nivel_riesgo(puntaje: float) -> str:
    """Clasifica el puntaje numérico en una categoría legible."""
    if puntaje >= UMBRAL_ALTO:
        return "alto"
    if puntaje >= UMBRAL_MEDIO:
        return "medio"
    return "bajo"


# ==========================================
# 3. Transformaciones y Agregaciones
# ==========================================
def analizar_matricula(m: Matricula) -> Mapping:
    """Transforma una matrícula en un registro de análisis (nuevo dict)."""
    p = puntaje_riesgo(m)
    return {
        "estudiante": m.estudiante,
        "curso": m.curso,
        "nota": m.nota,
        "asistencia": m.asistencia,
        "horas_estudio": m.horas_estudio,
        "puntaje_riesgo": p,
        "nivel_riesgo": nivel_riesgo(p),
        "aprobado": m.nota >= APROBADO and m.asistencia >= ASISTENCIA_MINIMA,
        "dominio": dict(m.dominio),
    }


def analizar(matriculas: Iterable[Matricula]) -> Tuple[Mapping, ...]:
    """Pipeline funcional: mapea el análisis sobre todas las matrículas."""
    return mapear(analizar_matricula, matriculas)


def resumen_por_curso(analisis: Iterable[Mapping]) -> Mapping:
    """Agrupa los análisis por curso y calcula métricas básicas."""
    grupos = agrupar_por(lambda a: a["curso"], analisis)
    return {
        curso: {
            "matriculados": len(items),
            "promedio_riesgo": promedio(a["puntaje_riesgo"] for a in items),
            "en_riesgo_alto": len(
                filtrar(lambda a: a["nivel_riesgo"] == "alto", items)
            ),
            "aprobados": len(filtrar(lambda a: a["aprobado"], items)),
        }
        for curso, items in grupos.items()
    }


def ranking_riesgo(analisis: Iterable[Mapping], n: int = 10) -> Tuple[Mapping, ...]:
    """Devuelve los 'n' estudiantes con mayor riesgo (ordenados)."""
    ordenado = ordenar_por(lambda a: a["puntaje_riesgo"], analisis, descendente=True)
    return ordenado[:n]