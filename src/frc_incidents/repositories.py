"""Adaptadores que traducen CSV sintéticos a objetos Python.

El repositorio se ocupa del formato del archivo, no de decidir categoría o
prioridad. Esta separación permite sustituir un CSV por una base de datos sin
reescribir las reglas del dominio.
"""

import csv
from pathlib import Path

from .domain import Incident


def _as_bool(value: str) -> bool:
    """Convierte el texto del CSV a booleano o falla de forma explícita."""
    normalized = value.strip().lower()
    # No usamos ``bool(value)``: en Python, ``bool("false")`` también es True
    # porque cualquier cadena no vacía se considera verdadera.
    if normalized not in {"true", "false"}:
        raise ValueError("urgent debe ser true o false")
    return normalized == "true"


class IncidentCsvRepository:
    """Lee las incidencias de entrada y deja su validación al dominio."""

    def load(self, path: str | Path) -> list[Incident]:
        """Devuelve una lista de ``Incident`` a partir de un CSV UTF-8."""
        with Path(path).open(encoding="utf-8", newline="") as handle:  # Tarea 2: abre CSV UTF-8 y maneja saltos de línea.
            return [  # Tarea 2: devuelve las filas convertidas a entidades del dominio.
                Incident(  # Tarea 2: construye una incidencia para cada fila del archivo.
                    incident_id=row["incident_id"],  # Tarea 2: lee el identificador de su columna.
                    description=row["description"],  # Tarea 2: copia la descripción para validarla en Incident.
                    amount_eur=float(row["amount_eur"]),  # Tarea 2: convierte el importe de texto a float.
                    urgent=_as_bool(row["urgent"]),  # Tarea 2: convierte true/false y rechaza otros valores.
                )
                for row in csv.DictReader(handle)  # Tarea 2: lee filas accediendo a columnas por nombre.
            ]  # Tarea 2: finaliza y devuelve la lista de incidencias.


class TrainingCsvRepository:
    """Lee pares ``(texto, categoría)`` para entrenar el clasificador dado."""

    def load(self, path: str | Path) -> list[tuple[str, str]]:
        """Conserva el contrato sencillo que espera ``classifier.fit``."""
        with Path(path).open(encoding="utf-8", newline="") as handle:
            return [(row["text"], row["category"]) for row in csv.DictReader(handle)]
