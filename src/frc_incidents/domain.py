"""Entidades de dominio e invariantes del Lab 1.

Una entidad de dominio representa información relevante para el negocio. Las
validaciones viven aquí para que se apliquen igual desde el CSV, el CLI o un
test. En un sistema bancario real, esta capa evita que un dato imposible avance
hasta una clasificación o un informe operativo.
"""

from dataclasses import dataclass


class DomainValidationError(ValueError):
    """Indica que un dato de dominio no cumple las reglas mínimas."""


@dataclass(frozen=True)
class Incident:
    """Incidencia FRC validada que puede entrar en el clasificador.

    ``frozen=True`` impide cambiar sus campos después de crearla. Así, la misma
    incidencia no puede tener un importe al clasificar y otro al priorizar.
    """

    incident_id: str
    description: str
    amount_eur: float
    urgent: bool

    def __post_init__(self) -> None:
        """Comprueba las reglas que siempre deben cumplir las incidencias."""
        # ``strip`` elimina espacios: un identificador formado solo por espacios
        # también se considera vacío.
        if not self.incident_id.strip():  # Tarea 1: detecta IDs vacíos incluso si solo contienen espacios.
            raise DomainValidationError("incident_id no puede estar vacío")  # Tarea 1: explica el dato inválido.
        if len(self.description.strip()) < 10:  # Tarea 1: verifica el mínimo tras quitar espacios externos.
            raise DomainValidationError("description debe tener al menos 10 caracteres")  # Tarea 1: informa el mínimo.
        if self.amount_eur < 0:  # Tarea 1: impide que un importe negativo avance por el flujo.
            raise DomainValidationError("amount_eur no puede ser negativo")  # Tarea 1: identifica la regla incumplida.


@dataclass(frozen=True)
class Prediction:
    """Salida explicada que se entrega para revisión humana."""

    incident_id: str
    category: str
    confidence: float
    priority: str
    explanation: str

    def __post_init__(self) -> None:
        """Evita probabilidades y prioridades fuera del contrato."""
        if not self.incident_id.strip():  # Tarea 1: mantiene la predicción vinculada a un ID real.
            raise DomainValidationError("incident_id no puede estar vacío")  # Tarea 1: explica el dato inválido.
        if not 0 <= self.confidence <= 1:  # Tarea 1: exige una confianza dentro del rango inclusivo [0, 1].
            raise DomainValidationError("confidence debe estar entre 0 y 1")  # Tarea 1: informa el rango permitido.
        if self.priority not in {"LOW", "MEDIUM", "HIGH"}:  # Tarea 1: limita la prioridad a las opciones del contrato.
            raise DomainValidationError("priority debe ser LOW, MEDIUM o HIGH")  # Tarea 1: enumera opciones válidas.
