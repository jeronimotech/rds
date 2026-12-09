---
title: Taxonomía
slug: taxonomy
---

# Taxonomía de categorías

Archivo legible por máquina: [`taxonomy/0.2/categories.json`](/taxonomy/0.2/categories.json)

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

## Dominios en 0.2

| Dominio | Estado | Alcance |
|---|---|---|
| `traffic` | stable | Parqueo, infracciones en movimiento, condición del vehículo |
| `infrastructure` | stable | Vías, andenes, ciclorrutas, semáforos, señalización, alumbrado, drenaje |
| `transit` | provisional | Calidad del servicio y seguridad operacional del transporte público |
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

## Cuando el catálogo legal es más grueso que la taxonomía

El código de infracción de una jurisdicción puede cubrir lo que RDS separa en varias categorías. En Colombia, por ejemplo, el código C.2 (estacionar en sitio prohibido) cubre tanto `traffic.parking.prohibited_zone` como `traffic.parking.double`, y el D.5 cubre tanto `traffic.moving.on_sidewalk` como `traffic.moving.on_bike_lane`.

- Un receptor cuya clasificación propia solo conoce el código legal DEBERÍA emitir el código RDS más general que siga siendo cierto (por ejemplo, `traffic.parking`) y dejar el código legal preciso en `legal_references`.
- Un cliente que conoce la situación específica (el reportante eligió "parqueado en la ciclorruta") DEBERÍA enviar el código RDS específico; el receptor agrega el código legal más grueso. La precisión nunca se descarta; solo no se inventa.

## Escritura de los códigos legales

Los códigos legales se copian como los publica la jurisdicción, pero un mismo código puede escribirse de más de una forma. En Colombia, el Manual de Infracciones escribe letra, punto y número sin relleno (`C.2`, `D.4`, `D.16`), mientras que las órdenes de comparendo y los sistemas de gestión documental usan letra y dos dígitos con cero de relleno (`C02`, `D04`, `D16`). Ambas formas designan la misma conducta.

- En una entrada de `legal_references`, `code` DEBERÍA usar la forma del instrumento oficial citado en `source`; `description` DEBERÍA llevar la redacción oficial.
- Los consumidores que crucen datos RDS con sistemas locales DEBERÍAN normalizar ambas formas antes de comparar.

## Nuevos en 0.2

| Código | Estado | Nombre | Propuesto por |
|---|---|---|---|
| `traffic.moving.restricted_zone_or_hours` | provisional | Circular por sitio restringido o en horario prohibido (pico y placa, restricción de carga) | Bogotá (SDM) — Colombia C.14 |
| `traffic.moving.illegal_overtaking` | provisional | Adelantamiento prohibido (berma, túnel, puente, curva, paso a nivel, cruce no regulado) | Bogotá (SDM) — Colombia D.6 |
| `transit.unsafe_refueling` | provisional | Tanquear un vehículo de transporte público con pasajeros a bordo | Bogotá (SDM) — Colombia E.1 |

## Extensión de la taxonomía

- **Extensión privada:** se usa `x-<namespace>.<code>` (p. ej. `x-bogota.ciclovia_dominical`). Es válida en todas partes, pero solo tiene sentido para quienes conocen el espacio de nombres. Los clientes DEBERÍAN enviar además el código padre estándar más cercano en `tags` o en las extensiones.
- **Propuesta de un código compartido:** se abre un issue con el código propuesto, nombres al menos en inglés y español, una definición y al menos una jurisdicción que lo vaya a usar. Ver [Gobernanza](governance).
