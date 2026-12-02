"""Acceso a datos: carga JSON y construye objetos de dominio inmutables."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Tuple

from .modelo import Curso, Estudiante, Matricula, Recurso, Tema


class RepositorioJSON:
    def __init__(self, ruta_datos) -> None:
        self.ruta = Path(ruta_datos)

    def _leer(self, nombre: str):
        with (self.ruta / nombre).open(encoding="utf-8") as f:
            return json.load(f)

    def estudiantes(self) -> Tuple[Estudiante, ...]:
        return tuple(Estudiante(**e) for e in self._leer("estudiantes.json"))

    def cursos(self) -> Tuple[Curso, ...]:
        return tuple(
            Curso(
                codigo=c["codigo"],
                nombre=c["nombre"],
                creditos=c["creditos"],
                prerrequisitos=tuple(c.get("prerrequisitos", [])),
                temas=tuple(c.get("temas", [])),
            )
            for c in self._leer("cursos.json")
        )

    def temas(self) -> Tuple[Tema, ...]:
        return tuple(Tema(**t) for t in self._leer("temas.json"))

    def recursos(self) -> Tuple[Recurso, ...]:
        return tuple(Recurso(**r) for r in self._leer("recursos.json"))

    def matriculas(self) -> Tuple[Matricula, ...]:
        return tuple(
            Matricula(
                estudiante=m["estudiante"],
                curso=m["curso"],
                nota=m["nota"],
                asistencia=m["asistencia"],
                horas_estudio=m["horas_estudio"],
                dominio=m.get("dominio", {}),
            )
            for m in self._leer("matriculas.json")
        )