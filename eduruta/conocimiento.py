"""Base de conocimiento Eduruta: hechos derivados + reglas académicas."""
from __future__ import annotations

from typing import Iterable, Sequence

from .logico import BaseConocimiento, Var
from .modelo import Curso, Estudiante, Recurso, Tema

# Variables reutilizadas en las reglas (se refrescan automáticamente en cada consulta)
E, C, T, D, U, R, P, P1 = (Var(n) for n in ("E", "C", "T", "D", "U", "R", "P", "P1"))


def _agregar_reglas(kb: BaseConocimiento) -> None:
    """Define las reglas académicas de la universidad."""
    
    # 1. Un estudiante está EN RIESGO si su nivel es 'alto'
    kb.regla(("en_riesgo", E, C), ("nivel_riesgo", E, C, "alto"))
    
    # 2. Un estudiante está EN RIESGO si su nivel es 'medio' Y además trabaja
    kb.regla(("en_riesgo", E, C), ("nivel_riesgo", E, C, "medio"), ("trabaja", E))

    # 3. Hay una BRECHA si el estudiante está inscrito en un curso,
    #    el curso tiene un tema con cierto umbral (U), y el dominio del estudiante (D) es menor a U
    kb.regla(
        ("brecha", E, T),
        ("inscrito", E, C),
        ("tema_curso", C, T, U),
        ("dominio", E, T, D),
        ("<", D, U),
    )

    # 4. PRIORIDAD ALTA: si está en riesgo, trabaja y tiene beca (necesita ayuda urgente)
    kb.regla(("prioridad", E, "alta"), ("en_riesgo", E, C), ("trabaja", E), ("beca", E))
    
    # 5. PRIORIDAD MEDIA: si está en riesgo pero NO trabaja
    kb.regla(("prioridad", E, "media"), ("en_riesgo", E, C), ("no", ("trabaja", E)))

    # 6. RECOMENDACIÓN: si hay una brecha en un tema, se busca un recurso para ese tema
    kb.regla(("recomendacion", E, T, R), ("brecha", E, T), ("recurso", T, R))

    # 7. ALERTA DE PRERREQUISITO: si está inscrito en un curso, pero no aprobó su prerrequisito
    kb.regla(
        ("alerta_prerrequisito", E, C),
        ("inscrito", E, C),
        ("prerrequisito", C, P),
        ("no", ("aprobo", E, P)),
    )


def construir_base(
    estudiantes: Sequence[Estudiante],
    cursos: Sequence[Curso],
    temas: Sequence[Tema],
    recursos: Sequence[Recurso],
    analisis: Iterable[dict],
) -> BaseConocimiento:
    """Convierte los datos del dominio y el análisis funcional en hechos lógicos."""
    kb = BaseConocimiento()
    umbrales = {t.codigo: t.umbral for t in temas}

    # --- Hechos de estudiantes ---
    for est in estudiantes:
        kb.hecho("estudiante", est.codigo, est.nombre)
        if est.trabaja:
            kb.hecho("trabaja", est.codigo)
        if est.beca:
            kb.hecho("beca", est.codigo)

    # --- Hechos de cursos y temas ---
    for c in cursos:
        for pre in c.prerrequisitos:
            kb.hecho("prerrequisito", c.codigo, pre)
        for t in c.temas:
            kb.hecho("tema_curso", c.codigo, t, umbrales.get(t, 70.0))

    for r in recursos:
        kb.hecho("recurso", r.tema, r.codigo) # Guardamos el código, luego lo cruzamos

    # --- Hechos derivados del análisis funcional ---
    for a in analisis:
        e, c = a["estudiante"], a["curso"]
        kb.hecho("inscrito", e, c)
        kb.hecho("nivel_riesgo", e, c, a["nivel_riesgo"])
        if a["aprobado"]:
            kb.hecho("aprobo", e, c)
        for tema, valor in a["dominio"].items():
            kb.hecho("dominio", e, tema, valor)

    _agregar_reglas(kb)
    return kb