---
title: Taxonomía
slug: taxonomy
---

# Taxonomía de categorías

Archivo legible por máquina: [`taxonomy/0.1/categories.json`](/taxonomy/0.1/categories.json)

## Códigos

Un código de categoría va en minúsculas, separado por puntos, de lo general a lo específico:

```
traffic.parking.bike_lane
└─domain └─group └─category
```

- Los códigos son **identificadores estables**. Los nombres y las descripciones pueden mejorarse; un código publicado nunca se reutiliza con otro significado.
- Un reporte DEBERÍA usar el código más específico que aplique. Un código padre (`traffic.parking`) es válido cuando el cliente no puede precisar más.
- Cada entrada es `stable` (normativa en esta versión) o `provisional` (puede cambiar antes de 1.0).
- Los nombres se ofrecen en inglés y español; se agradecen más idiomas.

## Dominios en 0.1

| Dominio | Estado | Alcance |
|---|---|---|
| `traffic` | stable | Parqueo, infracciones en movimiento, condición del vehículo |
| `infrastructure` | stable | Vías, andenes, ciclorrutas, semáforos, señalización, alumbrado, drenaje |
| `transit` | provisional | Calidad del servicio de transporte público |
| `public_space` | provisional | Obstrucción, arrojo de residuos, vandalismo |
| `environment` | provisional | Ruido, árboles, agua |
| `safety` | provisional | Peligros en la vía, siniestros menores |
| `other` | stable | Cualquier otra cosa |

## Códigos locales y referencias normativas

Las ciudades tienen sus propios catálogos de servicios y sus propias leyes. RDS conserva ambos, sin forzarlos dentro del código compartido:

```json
"category": {
  "code": "traffic.parking.bike_lane",
  "local_code": "BIKE_LANE_PARKING",
  "legal_references": [
    { "jurisdiction_id": "co", "code": "C02", "source": "Ley 769 de 2002, art. 131" }
  ]
}
```

- `local_code` es el código propio del receptor (por ejemplo, su `service_code` de Open311).
- `legal_references` vincula el reporte con la norma a la que se refiere. Un receptor DEBERÍA publicar, para su jurisdicción, una tabla de correspondencia entre códigos RDS y códigos normativos para que los clientes puedan diligenciar este campo.

La referencia normativa anterior es ilustrativa; cada jurisdicción mantiene su propia tabla.

## Extensión de la taxonomía

- **Extensión privada:** se usa `x-<namespace>.<code>` (p. ej. `x-bogota.ciclovia_dominical`). Es válida en todas partes, pero solo tiene sentido para quienes conocen el espacio de nombres. Los clientes DEBERÍAN enviar además el código padre estándar más cercano en `tags` o en las extensiones.
- **Propuesta de un código compartido:** se abre un issue con el código propuesto, nombres al menos en inglés y español, una definición y al menos una jurisdicción que lo vaya a usar. Ver [Gobernanza](governance).
