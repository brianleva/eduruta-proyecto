"""Paradigma LÓGICO: hechos, reglas, unificación, backtracking y negación por fallo.

Mini-motor estilo Prolog implementado en Python puro.
Permite consultas declarativas como: consultar(kb, [("en_riesgo", E, C)], (E, C))
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import count
from typing import Dict, List, Optional, Tuple


class Var:
    """Variable lógica. Su identidad es su uid, no su nombre."""
    _uid = count()

    def __init__(self, nombre: str = "X"):
        self.nombre = nombre
        self.uid = next(Var._uid)

    def __repr__(self) -> str:
        return f"?{self.nombre}"


@dataclass(frozen=True)
class Regla:
    cabeza: Tuple
    cuerpo: Tuple[Tuple, ...]


class BaseConocimiento:
    """Contenedor de hechos y reglas, indexado por nombre de predicado."""
    def __init__(self) -> None:
        self._hechos: List[Tuple] = []
        self._reglas: List[Regla] = []

    def hecho(self, *terminos) -> None:
        self._hechos.append(tuple(terminos))

    def regla(self, cabeza: Tuple, *cuerpo: Tuple) -> None:
        self._reglas.append(Regla(tuple(cabeza), tuple(cuerpo)))

    def hechos(self, nombre: str):
        return (h for h in self._hechos if h[0] == nombre)

    def reglas(self, nombre: str):
        return (r for r in self._reglas if r.cabeza[0] == nombre)


# ==========================================
# Unificación y Resolución SLD
# ==========================================
def _caminar(t, env):
    while isinstance(t, Var) and t.uid in env:
        t = env[t.uid]
    return t


def _unificar(a, b, env):
    a, b = _caminar(a, env), _caminar(b, env)
    if isinstance(a, Var) and isinstance(b, Var) and a.uid == b.uid:
        return env
    if isinstance(a, Var):
        return {**env, a.uid: b}
    if isinstance(b, Var):
        return {**env, b.uid: a}
    if isinstance(a, tuple) and isinstance(b, tuple):
        if len(a) != len(b):
            return None
        for x, y in zip(a, b):
            env = _unificar(x, y, env)
            if env is None:
                return None
        return env
    return env if a == b else None


def _cmp(op):
    def objetivo(args, env):
        vals = [_caminar(a, env) for a in args]
        if any(isinstance(v, Var) for v in vals):
            return None
        try:
            return env if op(*vals) else None
        except TypeError:
            return None
    return objetivo


BUILTINS = {
    ">": _cmp(lambda a, b: a > b),
    "<": _cmp(lambda a, b: a < b),
    ">=": _cmp(lambda a, b: a >= b),
    "<=": _cmp(lambda a, b: a <= b),
    "==": _cmp(lambda a, b: a == b),
    "=/=": _cmp(lambda a, b: a != b),
}


def _fresca(regla: Regla) -> Regla:
    """Renombra las variables de la regla para cada invocación (evita colisiones)."""
    mapa: Dict[int, Var] = {}

    def copia(t):
        if isinstance(t, Var):
            if t.uid not in mapa:
                mapa[t.uid] = Var(t.nombre)
            return mapa[t.uid]
        if isinstance(t, tuple):
            return tuple(copia(x) for x in t)
        return t

    return Regla(copia(regla.cabeza), tuple(copia(m) for m in regla.cuerpo))


def _resolver(metas: Tuple[Tuple, ...], env, kb: BaseConocimiento):
    if not metas:
        yield env
        return

    meta, resto = metas[0], metas[1:]
    nombre = meta[0]

    # Negación por fallo (no)
    if nombre == "no":
        sub = meta[1]
        if not any(True for _ in _resolver((sub,), env, kb)):
            yield from _resolver(resto, env, kb)
        return

    # Comparaciones (>, <, etc.)
    if nombre in BUILTINS:
        nuevo = BUILTINS[nombre](meta[1:], env)
        if nuevo is not None:
            yield from _resolver(resto, nuevo, kb)
        return

    # Buscar en hechos
    for h in kb.hechos(nombre):
        e = _unificar(meta, h, env)
        if e is not None:
            yield from _resolver(resto, e, kb)

    # Buscar en reglas
    for r in kb.reglas(nombre):
        rf = _fresca(r)
        e = _unificar(meta, rf.cabeza, env)
        if e is not None:
            yield from _resolver(rf.cuerpo + resto, e, kb)


def consultar(kb: BaseConocimiento, metas, variables, limite: Optional[int] = None):
    """Devuelve una tupla de tuplas con las soluciones encontradas (sin duplicados)."""
    resultados, vistos = [], set()
    for env in _resolver(tuple(metas), {}, kb):
        fila = tuple(_caminar(v, env) for v in variables)
        if any(isinstance(x, Var) for x in fila) or fila in vistos:
            continue
        vistos.add(fila)
        resultados.append(fila)
        if limite and len(resultados) >= limite:
            break
    return tuple(resultados)