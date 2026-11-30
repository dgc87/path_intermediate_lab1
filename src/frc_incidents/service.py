"""Casos de uso: clasificación, prioridad y exportación.

Esta capa coordina piezas ya especializadas. El clasificador propone una
categoría; la política calcula una prioridad operativa; el servicio combina
ambas sin convertir ninguna de ellas en una decisión bancaria automática.
"""

import json
from dataclasses import asdict
from pathlib import Path
from typing import Protocol

from .domain import Incident, Prediction


class Classifier(Protocol):
    """Contrato mínimo que debe cumplir cualquier clasificador compatible."""

    def predict(self, text: str) -> tuple[str, float]: ...


class PriorityPolicy:
    """Regla didáctica, explícita y auditable de priorización."""

    def calculate(self, incident: Incident) -> str:
        """Calcula prioridad usando solo urgencia e importe sintético."""
        # La urgencia prevalece aunque el importe sea bajo. Un importe igual o
        # superior a 10 000 también requiere atención prioritaria en el Lab.
        if incident.urgent or incident.amount_eur >= 10_000:  # Tarea 4: prioriza urgencias o importes desde 10.000 EUR.
            return "HIGH"  # Tarea 4: asigna prioridad alta si se cumple cualquiera de esos criterios.
        if incident.amount_eur >= 1_000:  # Tarea 4: distingue importes medios del nivel bajo.
            return "MEDIUM"  # Tarea 4: asigna nivel medio entre 1.000 y menos de 10.000 EUR.
        return "LOW"  # Tarea 4: asigna nivel bajo a importes menores de 1.000 EUR no urgentes.


class IncidentClassificationService:
    """Orquesta la clasificación de una o varias incidencias."""

    def __init__(self, classifier: Classifier, priority_policy: PriorityPolicy) -> None:
        # Recibir las dependencias desde fuera facilita probar el servicio con
        # un clasificador controlado y sustituir implementaciones.
        self.classifier = classifier
        self.priority_policy = priority_policy

    def classify(self, incident: Incident) -> Prediction:
        """Construye una predicción trazable para una incidencia."""
        # Categoría y prioridad son dimensiones distintas: el modelo interpreta
        # el texto; la política aplica reglas operativas visibles.
        category, confidence = self.classifier.predict(incident.description)  # Tarea 5: pide categoría/confianza al clasificador inyectado.
        priority = self.priority_policy.calculate(incident)  # Tarea 5: delega prioridad en la política, separada del modelo.
        explanation = (  # Tarea 5: prepara una explicación de categoría, confianza y criterio de prioridad.
            f"El clasificador propone {category} con confianza {confidence:.4f}; "  # Tarea 5: incluye categoría y confianza.
            f"prioridad {priority} asignada según urgencia e importe."  # Tarea 5: comunica la prioridad y su base.
        )
        return Prediction(  # Tarea 5: construye una predicción validada y vinculada a la incidencia.
            incident_id=incident.incident_id,  # Tarea 5: conserva el ID para poder rastrear el resultado.
            category=category,  # Tarea 5: guarda la categoría sugerida por el clasificador.
            confidence=confidence,  # Tarea 5: guarda la confianza devuelta por el clasificador.
            priority=priority,  # Tarea 5: guarda la prioridad calculada por la política.
            explanation=explanation,  # Tarea 5: adjunta el texto que se exportará para revisión humana.
        )  # Tarea 5: devuelve la predicción completa y validada.

    def classify_all(self, incidents: list[Incident]) -> list[Prediction]:
        """Aplica el mismo caso de uso a todas las incidencias, en orden."""
        return [self.classify(incident) for incident in incidents]


class JsonPredictionWriter:
    """Adaptador de salida que serializa predicciones en JSON legible."""

    def write(self, predictions: list[Prediction], path: str | Path) -> None:
        """Crea la carpeta de destino y escribe todas las predicciones."""
        destination = Path(path)
        # ``parents=True`` crea también carpetas intermedias; ``exist_ok=True``
        # permite repetir la ejecución sin fallar si ya existen.
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(
            # ``asdict`` convierte cada dataclass en un diccionario serializable.
            json.dumps([asdict(item) for item in predictions], ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
