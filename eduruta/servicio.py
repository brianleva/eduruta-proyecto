"""Servicio orquestador: integra el pipeline funcional con el motor lógico."""
from __future__ import annotations

from . import funcional
from .conocimiento import construir_base
from .logico import Var, consultar

E, C, T, R = (Var(n) for n in ("E", "C", "T", "R"))


class ServicioAcademico:
    def __init__(self, repositorio) -> None:
        self.repo = repositorio

    def generar_reporte(self, estudiante_filtro: str | None = None) -> dict:
        # 1. Cargar datos
        estudiantes = self.repo.estudiantes()
        cursos = self.repo.cursos()
        temas = self.repo.temas()
        recursos = self.repo.recursos()
        matriculas = self.repo.matriculas()

        # 2. PARADIGMA FUNCIONAL: Cálculo de riesgo
        analisis = funcional.analizar(matriculas)

        # 3. PARADIGMA LÓGICO: Hechos + Reglas
        kb = construir_base(estudiantes, cursos, temas, recursos, analisis)

        # 4. Consultar inferencias
        # (Si hay un filtro de estudiante, lo aplicamos en las consultas después)
        en_riesgo = consultar(kb, [("en_riesgo", E, C)], (E, C))
        brechas = consultar(kb, [("brecha", E, T)], (E, T))
        recomendaciones = consultar(kb, [("recomendacion", E, T, R)], (E, T, R))
        prioridades = consultar(kb, [("prioridad", E, "alta")], (E,))
        alertas = consultar(kb, [("alerta_prerrequisito", E, C)], (E, C))

        # 5. Armar el reporte estructurado
        reporte = {
            "riesgo_academico": [
                {"estudiante": e, "curso": c} for e, c in en_riesgo
                if not estudiante_filtro or e == estudiante_filtro
            ],
            "prioridad_alta": [
                {"estudiante": e} for e in [x[0] for x in prioridades]
                if not estudiante_filtro or e == estudiante_filtro
            ],
            "brechas_detectadas": [
                {"estudiante": e, "tema": t} for e, t in brechas
                if not estudiante_filtro or e == estudiante_filtro
            ],
            "recomendaciones": [
                {"estudiante": e, "tema": t, "recurso": r} for e, t, r in recomendaciones
                if not estudiante_filtro or e == estudiante_filtro
            ],
            "alertas_prerrequisito": [
                {"estudiante": e, "curso": c} for e, c in alertas
                if not estudiante_filtro or e == estudiante_filtro
            ]
        }

        return reporte