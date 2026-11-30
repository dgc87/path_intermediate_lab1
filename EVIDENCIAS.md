# Evidencias de mi práctica

## Identificación

Alumno/equipo: David Garcia Castaño.
Fecha de comprobación: 2026-11-30.
Python: 3.12.10, usando `.venv`.

## Comprobaciones reales

| Comando o escenario | Resultado obtenido | Evidencia |
|---|---|---|
| `.\.venv\Scripts\python.exe -m pytest -q` | `16 passed` | Suite completa en [tests/test_lab.py](./tests/test_lab.py). |
| Pruebas de dominio: `test_incident_rejects_negative_amount` y `test_prediction_rejects_invalid_confidence_and_priority` | `2 passed`. La comprobación manual adicional aceptó un objeto válido y rechazó ID vacío, descripción corta, importe negativo, confianza NaN y prioridad desconocida. | [domain.py](./src/frc_incidents/domain.py) y pruebas de dominio. |
| Pruebas CSV: `test_csv_repository_loads_synthetic_incidents` y `test_csv_repository_rejects_invalid_urgent` | `2 passed`; `urgent=yes` se rechaza con `ValueError`. | [repositories.py](./src/frc_incidents/repositories.py) y pruebas CSV. |
| `.\.venv\Scripts\python.exe -c "from frc_incidents.repositories import IncidentCsvRepository, TrainingCsvRepository; incidents=IncidentCsvRepository().load('data/incidents.csv'); training=TrainingCsvRepository().load('data/training.csv'); print(f'incidents={len(incidents)}, training={len(training)}, urgent={[i.urgent for i in incidents]}')"` | `incidents=3, training=6, urgent=[False, True, False]`. | [data/incidents.csv](./data/incidents.csv) y [data/training.csv](./data/training.csv). |
| `.\.venv\Scripts\python.exe -m pytest -q tests/test_lab.py::test_priority_policy` | `8 passed`: conserva los 4 casos originales y añade los límites 999,99 / 1.000 / 9.999,99 / 10.000. | [tests/test_lab.py](./tests/test_lab.py). |
| `.\.venv\Scripts\python.exe -m frc_incidents.cli --training data/training.csv --input data/incidents.csv --output output/predictions.json` | Procesó 3 incidencias y creó `output/predictions.json`. | [src/frc_incidents/cli.py](./src/frc_incidents/cli.py) y `output/predictions.json` (salida generada, ignorada por Git). |
| `.\.venv\Scripts\python.exe -c "import json; p=json.load(open('output/predictions.json', encoding='utf-8')); expected={'incident_id','category','confidence','priority','explanation'}; assert len(p)==3 and all(set(x)==expected for x in p); print('JSON valid: 3 predictions and five fields each')"` | JSON UTF-8 legible: 3 entradas, cada una con las cinco claves esperadas. | Validación de `output/predictions.json`. |
| Comprobación manual de `JsonPredictionWriter` con un destino temporal cuyo directorio no existía | Creó la carpeta y escribió JSON que se pudo leer con UTF-8. | [src/frc_incidents/service.py](./src/frc_incidents/service.py), `JsonPredictionWriter.write`. |

El JSON generado contiene:

| ID | Categoría | Confianza | Prioridad |
|---|---|---:|---|
| FRC-101 | `card_fraud` | 0.9792 | `LOW` |
| FRC-102 | `transfer_risk` | 0.9538 | `HIGH` |
| FRC-103 | `kyc_review` | 0.9748 | `LOW` |

Cada entrada también incluye una explicación que menciona categoría, confianza y que la prioridad se asigna según urgencia e importe.

## Casos positivos y negativos

- **Positivo:** `FRC-102` (`Transferencia urgente a beneficiario nuevo`, 12.500 EUR, urgente) produjo `transfer_risk`, confianza `0.9538` y prioridad `HIGH`. La predicción conserva su ID y explicación en el JSON.
- **Negativo de dominio:** `Incident("INC-X", "Descripción válida", -1, False)` lanza `DomainValidationError`; la prueba de importe negativo pasa.
- **Negativo de CSV:** una fila cuyo valor `urgent` es `yes` se rechaza con `ValueError("urgent debe ser true o false")`; la prueba correspondiente pasa.

## Decisiones y limitaciones

1. **Categoría y prioridad son decisiones separadas:** el clasificador estima la categoría a partir del texto; `PriorityPolicy` calcula una prioridad determinista por urgencia e importe. Así se puede explicar y probar cada resultado por separado.
2. **El CSV no valida reglas de negocio por su cuenta:** el repositorio convierte los campos (`float` y booleano) y construye `Incident`; la entidad aplica sus invariantes. Para urgencia se acepta `true` o `false`, no la conversión genérica `bool("false")`.

**Limitación:** los seis ejemplos de entrenamiento y las tres incidencias son sintéticos. La confianza del modelo no demuestra que una operación sea fraudulenta; el resultado es orientativo y requiere revisión humana, no ejecuta acciones bancarias.

## Ayuda consultada y comprensión

Se consultaron [GUIA_ALUMNO.md](./GUIA_ALUMNO.md) y [RUBRICA.md](./RUBRICA.md), además de asistencia de Copilot. Las indicaciones se contrastaron ejecutando las pruebas y el CLI, y leyendo el JSON generado.

Recorrido: `IncidentCsvRepository` lee cada fila y convierte importe y urgencia; `Incident.__post_init__` valida los datos. El clasificador entrenado con `training.csv` propone categoría y confianza según la descripción. `PriorityPolicy` calcula independientemente la prioridad. El servicio reúne los campos en `Prediction` con una explicación, y el CLI escribe las predicciones como JSON UTF-8. La categoría es una estimación probabilística; la prioridad es una regla determinista. Una invariante de dominio es que el importe no puede ser negativo.

## Autoevaluación provisional

Puntuación propuesta según el código, pruebas y ejecución registrados; no es una calificación docente. Los cuatro puntos de explicación personal quedan pendientes de que el alumno confirme que puede explicar el recorrido con sus propias palabras.

| Subcriterio de RUBRICA.md | Puntos | Evidencia |
|---|---:|---|
| `Incident` y `Prediction` son dataclasses congeladas | 4/4 | [domain.py](./src/frc_incidents/domain.py), `@dataclass(frozen=True)`. |
| Rechaza ID vacío y descripción menor de diez caracteres | 4/4 | Validaciones de `__post_init__` y comprobación manual de dominio registrada arriba. |
| Rechaza importe negativo | 4/4 | `test_incident_rejects_negative_amount`. |
| Rechaza confianza fuera de `[0,1]` y prioridad desconocida | 3/3 | `test_prediction_rejects_invalid_confidence_and_priority` y comprobación manual de NaN. |
| Carga tres `Incident` desde el CSV | 5/5 | Conteo registrado: `incidents=3`. |
| Convierte `false` a `False` y rechaza urgencia inválida | 5/5 | Conteo de booleanos y `test_csv_repository_rejects_invalid_urgent`. |
| Carga pares de entrenamiento y mantiene la validación del dominio | 5/5 | Conteo de seis ejemplos y construcción de `Incident` en [repositories.py](./src/frc_incidents/repositories.py). |
| Usa `fit`/`predict` sin reimplementar Naive Bayes | 5/5 | [classifier.py](./src/frc_incidents/classifier.py), [service.py](./src/frc_incidents/service.py) y ejecución del CLI. |
| Conserva categoría no vacía y confianza válida | 5/5 | `test_classifier_tokenizes_and_predicts` y predicciones JSON registradas. |
| Urgencia o importe de al menos 10.000 produce `HIGH` | 5/5 | Casos parametrizados de 10.000 y urgencia con importe bajo. |
| Entre 1.000 y menos de 10.000 produce `MEDIUM`; por debajo, `LOW` | 5/5 | Casos parametrizados de 999,99 / 1.000 / 9.999,99. |
| Demuestra todos los límites de prioridad solicitados | 5/5 | `test_priority_policy`, 8 casos aprobados: 4 originales y 4 añadidos. |
| El servicio recibe dependencias y delega categoría y prioridad | 5/5 | `Classifier` como `Protocol` y método `classify` en [service.py](./src/frc_incidents/service.py). |
| Conserva identificador, orden y número de entradas | 5/5 | JSON con IDs FRC-101, FRC-102, FRC-103 en el mismo orden; 3 entradas. |
| Cada predicción contiene una explicación coherente | 5/5 | JSON validado con los cinco campos; explicación incluye categoría, confianza y prioridad. |
| El CLI procesa los tres registros de las rutas indicadas | 5/5 | Ejecución real del CLI y `test_cli_processes_all_incidents`. |
| JSON UTF-8 válido y salida creada | 5/5 | JSON leído y validado; el writer crea el directorio de destino si falta. |
| Suite completa sin desactivar aserciones | 5/5 | `.\.venv\Scripts\python.exe -m pytest -q`: `16 passed`. |
| Evidencia de límites y rechazo de urgencia inválida | 5/5 | `test_priority_policy` y `test_csv_repository_rejects_invalid_urgent`. |
| Explica categoría frente a prioridad y una invariante | 0/4, pendiente | La explicación está redactada arriba; el alumno debe confirmarla o ponerla en sus propias palabras. |
| Registra comandos, resultados reales y ayuda consultada | 3/3 | Tablas de comprobaciones y apartado de ayuda consultada. |
| Declara datos sintéticos, limitación y decisión humana | 3/3 | Apartado de decisiones y limitaciones. |
| **Total provisional** | **96/100** | **Pendiente de validar personalmente los cuatro puntos de explicación.** |
