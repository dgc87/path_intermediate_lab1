# Informe paso a paso de la práctica

Este documento describe cómo se completó el Lab 1 siguiendo [GUIA_ALUMNO.md](./GUIA_ALUMNO.md). Distingue las piezas implementadas para la práctica de los componentes que la guía ya proporcionaba.

## 1. Revisar el objetivo y el flujo

La aplicación lee dos archivos CSV: uno con ejemplos etiquetados para entrenar el clasificador y otro con incidencias que se quieren clasificar. El flujo completo es:

```text
training.csv -> TrainingCsvRepository -> clasificador.fit(...)
incidents.csv -> IncidentCsvRepository -> Incident validado
Incident -> clasificador.predict(descripción) + PriorityPolicy
           -> Prediction explicada -> JSON UTF-8
```

La categoría se estima a partir del texto. La prioridad es una regla determinista basada en urgencia e importe; no es una decisión bancaria automática.

## 2. Tarea 1: modelar `Incident` y `Prediction`

**Archivo:** [src/frc_incidents/domain.py](./src/frc_incidents/domain.py)

1. Se mantuvieron las dos entidades como `@dataclass(frozen=True)`, para que sus valores no puedan cambiar después de construirlas.
2. `Incident.__post_init__` comprueba que:
   - `incident_id` no esté vacío, incluidos los casos que solo contienen espacios.
   - La descripción tenga al menos 10 caracteres después de quitar espacios externos.
   - El importe no sea negativo.
3. `Prediction.__post_init__` comprueba que el identificador no esté vacío, que `confidence` esté en el intervalo inclusivo `[0, 1]` y que `priority` sea `LOW`, `MEDIUM` o `HIGH`.
4. Los incumplimientos lanzan `DomainValidationError`, una excepción propia derivada de `ValueError`, con mensajes que indican la regla incumplida.

La validación se realiza en el dominio para que se aplique igual tanto al crear objetos desde CSV como desde otros puntos del programa.

## 3. Tarea 2: cargar los CSV

**Archivo:** [src/frc_incidents/repositories.py](./src/frc_incidents/repositories.py)

1. `IncidentCsvRepository.load` abre el archivo como UTF-8 y con `newline=""`, y recorre las filas con `csv.DictReader`, que permite leer por nombre de columna.
2. Convierte `amount_eur` de texto a `float`.
3. Convierte `urgent` usando `_as_bool`. Se aceptan `true` y `false`; otro valor, como `yes`, produce `ValueError`. No se usa `bool("false")`, que en Python daría `True`.
4. Construye un `Incident` por fila. El constructor activa las validaciones de la Tarea 1.
5. `TrainingCsvRepository.load`, ya proporcionado, conserva cada ejemplo como un par `(text, category)`.

**Comprobación real:** se cargaron 3 incidencias y 6 ejemplos de entrenamiento. Las urgencias leídas fueron `[False, True, False]`.

## 4. Tarea 3: integrar el clasificador proporcionado

**Archivo proporcionado, no reimplementado:** [src/frc_incidents/classifier.py](./src/frc_incidents/classifier.py)

1. Se respetó el contrato existente: `fit` recibe pares `(texto, categoría)` y `predict` recibe texto y devuelve `(categoría, confianza)`.
2. La composición del CLI carga los ejemplos y entrena una instancia del clasificador antes de clasificar las incidencias.
3. La prueba `test_classifier_tokenizes_and_predicts` comprueba que `tokenize` normaliza mayúsculas y puntuación, y que la predicción tiene categoría no vacía y confianza entre 0 y 1.

No se modificó el algoritmo Naive Bayes, tal como pide la guía.

## 5. Tarea 4: aplicar la política de prioridad

**Archivo:** [src/frc_incidents/service.py](./src/frc_incidents/service.py)  
**Pruebas:** [tests/test_lab.py](./tests/test_lab.py)

`PriorityPolicy.calculate` aplica las condiciones en orden, para que la urgencia y el umbral superior tengan precedencia:

| Condición | Prioridad |
|---|---|
| Incidencia urgente o importe `>= 10.000 EUR` | `HIGH` |
| En otro caso, importe `>= 1.000 EUR` | `MEDIUM` |
| Importe menor de `1.000 EUR` y no urgente | `LOW` |

La prueba parametrizada conserva los cuatro escenarios originales (`20/LOW`, `1.500/MEDIUM`, `12.000/HIGH` y urgencia con importe bajo) y añade cuatro límites: `999,99`, `1.000`, `9.999,99` y `10.000`. El resultado fue **8 pruebas aprobadas**.

## 6. Tarea 5: orquestar y explicar las predicciones

**Archivo:** [src/frc_incidents/service.py](./src/frc_incidents/service.py)

1. El servicio recibe el clasificador mediante el protocolo `Classifier`, no depende de la clase concreta que implemente el modelo.
2. `classify` entrega la descripción al clasificador y la incidencia a `PriorityPolicy`.
3. Con esos resultados crea un `Prediction` que conserva el identificador e incluye categoría, confianza, prioridad y explicación.
4. La explicación identifica la categoría y confianza propuestas y señala que la prioridad se asigna según urgencia e importe.
5. `classify_all`, ya proporcionado, aplica el caso de uso a cada incidencia y conserva el orden.
6. `JsonPredictionWriter`, ya proporcionado, serializa los campos de las dataclasses como JSON UTF-8, crea el directorio si falta y escribe una salida indentada. Se comprobó también con un destino temporal cuyo directorio no existía.

## 7. Tarea 6: ejecutar el CLI de extremo a extremo

**Archivo proporcionado y no modificado:** [src/frc_incidents/cli.py](./src/frc_incidents/cli.py)

El CLI ya define `--training`, `--input` y `--output`, y compone repositorios, clasificador, servicio y writer. Se ejecutó con:

```powershell
.\.venv\Scripts\python.exe -m frc_incidents.cli --training data/training.csv --input data/incidents.csv --output output/predictions.json
```

Procesó las tres incidencias y creó `output/predictions.json`. Se leyó el archivo con UTF-8 y se comprobó que contiene tres predicciones, cada una con exactamente estas cinco claves: `incident_id`, `category`, `confidence`, `priority` y `explanation`.

| ID | Categoría | Confianza | Prioridad |
|---|---|---:|---|
| FRC-101 | `card_fraud` | 0.9792 | `LOW` |
| FRC-102 | `transfer_risk` | 0.9538 | `HIGH` |
| FRC-103 | `kyc_review` | 0.9748 | `LOW` |

## 8. Pruebas y verificaciones finales

Se usó el entorno del proyecto, Python **3.12.10**:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Resultado: **16 passed**.

También se ejecutaron selectores concretos:

| Comprobación | Resultado |
|---|---:|
| Validaciones de dominio: importe negativo, confianza inválida y prioridad desconocida | 2 passed |
| Lectura de incidencias y rechazo de urgencia inválida | 2 passed |
| Límites y precedencia de prioridad: 4 escenarios originales y 4 límites añadidos | 8 passed |
| Suite completa | 16 passed |

Las evidencias y comandos se registraron además en [EVIDENCIAS.md](./EVIDENCIAS.md).

## 9. Archivos implicados

- Modificados para completar la práctica: [domain.py](./src/frc_incidents/domain.py), [repositories.py](./src/frc_incidents/repositories.py), [service.py](./src/frc_incidents/service.py) y [test_lab.py](./tests/test_lab.py).
- Documentación de evidencias: [EVIDENCIAS.md](./EVIDENCIAS.md).
- Componentes estudiados y utilizados sin reescribir: [classifier.py](./src/frc_incidents/classifier.py) y [cli.py](./src/frc_incidents/cli.py).
- Salida local generada por el CLI: `output/predictions.json`; está ignorada por Git.

## 10. Limitación y revisión humana

Los seis ejemplos de entrenamiento y las tres incidencias son datos sintéticos. Una confianza alta no prueba que exista fraude ni sustituye una revisión humana. La aplicación solo genera predicciones explicables para evaluación; no ejecuta acciones bancarias.
