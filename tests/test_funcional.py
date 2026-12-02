import pytest
from eduruta.modelo import Matricula
from eduruta import funcional

def test_puntaje_riesgo_limites():
    # Una matrícula perfecta debe tener riesgo 0
    m_perfecta = Matricula(estudiante="E1", curso="C1", nota=20.0, asistencia=100.0, horas_estudio=20.0)
    assert funcional.puntaje_riesgo(m_perfecta) == 0.0

    # Una matrícula con todo en cero debe tener riesgo máximo (1.0)
    m_pesima = Matricula(estudiante="E2", curso="C1", nota=0.0, asistencia=0.0, horas_estudio=0.0)
    assert funcional.puntaje_riesgo(m_pesima) == 1.0

def test_nivel_riesgo():
    assert funcional.nivel_riesgo(0.7) == "alto"
    assert funcional.nivel_riesgo(0.5) == "medio"
    assert funcional.nivel_riesgo(0.2) == "bajo"