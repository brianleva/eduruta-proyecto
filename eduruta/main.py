"""Interfaz de línea de comandos (CLI) para el sistema EduRuta."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .repositorio import RepositorioJSON
from .servicio import ServicioAcademico


def main():
    parser = argparse.ArgumentParser(
        description="EduRuta: Sistema de Diagnóstico de Riesgo Académico"
    )
    parser.add_argument(
        "--estudiante",
        type=str,
        help="Filtrar el reporte por el código de un estudiante (ej. E001)",
    )
    args = parser.parse_args()

    # 1. Localizar la carpeta data (asumiendo que main.py está en eduruta/)
    ruta_actual = Path(__file__).resolve().parent
    ruta_datos = ruta_actual.parent / "data"

    # 2. Inicializar el sistema
    repo = RepositorioJSON(ruta_datos)
    servicio = ServicioAcademico(repo)

    # 3. Generar el reporte aplicando el filtro si existe
    reporte = servicio.generar_reporte(estudiante_filtro=args.estudiante)

    # 4. Guardar el reporte en un archivo JSON
    archivo_salida = ruta_actual.parent / "reporte_eduruta.json"
    with archivo_salida.open("w", encoding="utf-8") as f:
        json.dump(reporte, f, indent=2, ensure_ascii=False)

    # 5. Mostrar un resumen amigable en la consola
    print("=" * 50)
    print("🎓 SISTEMA EDURUTA - REPORTE GENERADO")
    print("=" * 50)
    
    if args.estudiante:
        print(f"🔍 Filtrando resultados para el estudiante: {args.estudiante}")
    
    print(f"\n⚠️  Alumnos en riesgo detectados: {len(reporte['riesgo_academico'])}")
    print(f"🚨 Alumnos con prioridad alta: {len(reporte['prioridad_alta'])}")
    print(f"📚 Brechas de aprendizaje: {len(reporte['brechas_detectadas'])}")
    print(f"🔗 Alertas de prerrequisitos: {len(reporte['alertas_prerrequisito'])}")
    
    print(f"\n💾 El reporte detallado ha sido guardado en: {archivo_salida.name}")
    print("=" * 50)


if __name__ == "__main__":
    main()