---
title: Modelo de datos
slug: data-model
---

# Modelo de datos

Todos los objetos son JSON (RFC 8259), en UTF-8. Las marcas de tiempo siguen RFC 3339 con desfase horario explícito. La geometría es GeoJSON (RFC 7946), WGS 84, `[longitude, latitude]`. Los identificadores son UUID (se RECOMIENDA v4 o v7). Todo objeto de nivel superior lleva `rds_version` (`"0.2"`).

**No** se permiten propiedades desconocidas en los objetos núcleo; los datos propios de cada implementación van en `extensions`, bajo un espacio de nombres que se controle (p. ej. `"extensions": { "multando": { "points": 20 } }`).

Esquemas: [`report.json`](/schemas/0.2/report.json) · [`status-event.json`](/schemas/0.2/status-event.json) · [`public-report.json`](/schemas/0.2/public-report.json) · [`common.json`](/schemas/0.2/common.json)

## Reporte

| Campo | Tipo | Oblig. | Privacidad | Descripción |
|---|---|---|---|---|
| `rds_version` | string | ✓ | public | `"0.2"` |
| `id` | UUID | ✓ | public | Generado por el **cliente**, único a nivel global, nunca reutilizado. Permite al cliente reintentar de forma segura (idempotencia). |
| `external_ids` | ExternalId[] | | public | Identificadores del mismo reporte en otros sistemas (`{system, id, url}`). |
| `jurisdiction_id` | string | ✓ | public | ISO 3166-1 alfa-2 + slugs locales: `co.bogota`, `co.cundinamarca.funza`. |
| `category` | CategoryRef | ✓ | public | `{code, taxonomy_version?, local_code?, legal_references?}`. Ver [Taxonomía](taxonomy). |
| `title` | string ≤200 | | public | |
| `description` | string ≤5000 | | restricted | Texto libre escrito por el reportante. Puede contener datos personales; los receptores DEBEN revisarlo antes de publicarlo. |
| `language` | BCP 47 | | public | p. ej. `es-CO`. |
| `occurred_at` | timestamp | ✓ | public | Cuándo se observó la situación. |
| `reported_at` | timestamp | ✓ | public | Cuándo la envió el reportante. |
| `location` | Location | ✓ | public* | Ver abajo. *Se reduce su precisión en el feed público cuando podría identificar una vivienda. |
| `subjects` | Subject[] | | sensitive | A quién o a qué se refiere el reporte (p. ej. un vehículo y su placa). |
| `evidence` | Evidence[] | | restricted | Fotos, video, audio, documentos. |
| `reporter` | Reporter | | restricted | Reportante seudónimo; `contact` solo con consentimiento. |
| `source` | Source | ✓ | public | `{client_id, client_name, client_version, channel}`. |
| `status` | Status | | public | Estado actual (= estado del último Evento de estado). Lo asigna el receptor. |
| `status_updated_at` | timestamp | | public | |
| `outcome` | Outcome | | public* | Resultado final cuando se resuelve. `reference` es restringido. |
| `assigned_to` | AgencyRef | | public | Entidad o dependencia responsable. |
| `priority` | enum | | public | `low` `normal` `high` `urgent`. |
| `duplicate_of` | UUID | | public | |
| `related_reports` | UUID[] | | public | |
| `callback_url` | URI | | restricted | Dónde se entregan los Eventos de estado (ver [API](api#2-webhooks-receptor--cliente)). |
| `tags` | string[] | | public | Etiquetas libres de campaña o proyecto, p. ej. `salvajes-en-la-via`. |
| `extensions` | object | | — | Extensiones con espacio de nombres. |

### Ubicación

| Campo | Tipo | Oblig. | Descripción |
|---|---|---|---|
| `geometry` | GeoJSON Point / LineString / Polygon | ✓ | Un LineString es útil para "toda la cuadra" o un tramo de ciclorruta. |
| `accuracy_m` | number | | Precisión horizontal estimada. |
| `source` | enum | | `gps` `network` `manual` `geocoded` `inferred` |
| `address` | Address | | `formatted, street, cross_street, neighborhood, locality, admin_area, postal_code, country` |
| `place_ref` | ExternalId | | Enlace a un activo conocido. Valores convencionales de `system`: `cds:curb_zone`, `cds:curb_area`, `cds:curb_space`, `cds:curb_object`, `gtfs:stop`; ver [Interoperabilidad con CDS](cds-interoperability). |

### Sujeto

`type` es uno de `vehicle` `person` `business` `asset` `animal` `other`. Para vehículos:

| Campo | Descripción |
|---|---|
| `plate` | Tal como se lee, en mayúsculas, sin separadores. **Sensible.** |
| `plate_country`, `plate_region` | ISO 3166-1 alfa-2 y región local. |
| `plate_confidence` | 0–1, cuando la lee un sistema ALPR/OCR. |
| `vehicle_class` | `car` `motorcycle` `bus` `minibus` `truck` `van` `taxi` `bicycle` `scooter` `moped` `tricycle` `animal_drawn` `other` `unknown` |
| `service_type` | `private` `public` `official` `diplomatic` `special` `unknown` |
| `make`, `model`, `color` | Texto libre. |

Los sujetos de tipo `person` NO DEBERÍAN llevar datos identificatorios en esta versión; se describe el comportamiento, no la identidad.

### Evidencia

| Campo | Oblig. | Descripción |
|---|---|---|
| `id` | ✓ | UUID. |
| `media_type` | ✓ | Tipo de medio IANA, p. ej. `image/jpeg`, `video/mp4`. |
| `sha256` | ✓¹ | SHA-256 en hexadecimal de los **bytes originales**, calculado al capturar. Permite a los receptores detectar manipulaciones y eliminar duplicados. |
| `integrity` | | `sha256` (predeterminado) o `unverified`. ¹`sha256` es obligatorio salvo que `integrity` sea `unverified`, caso en el que DEBE omitirse. Se usa `unverified` para evidencia antigua o de terceros a la que nunca se le calculó el hash al capturarla, para poder contarla sin hacerla pasar por evidencia a prueba de manipulación. Los consumidores NO DEBEN tratar la evidencia `unverified` como prueba de integridad. *(0.2)* |
| `url` | | Dónde obtiene el receptor el original. PUEDE ser una URL firmada de corta duración. |
| `public_url` | | Derivado anonimizado que es seguro publicar. |
| `size_bytes`, `duration_s` | | |
| `captured_at`, `capture_location` | | Tomados del dispositivo en el momento de la captura, no en el de la carga. |
| `capture_device` | | `{kind, app, attestation}`; `attestation` puede llevar un token de integridad de la plataforma o una referencia a un manifiesto C2PA. |
| `role` | | `primary` `context` `plate` `document` |
| `redaction` | | `{faces, plates, method}` — qué se difuminó en `public_url`. |

### Reportante

`{id, type, verified, verification_level, contact?, wants_updates}`. `id` es un **seudónimo estable con alcance limitado al cliente**: nunca un correo electrónico, un número de teléfono ni un documento de identidad. `type`: `citizen` `official` `operator` `sensor` `organization` `anonymous`. `contact` DEBE enviarse solo si el reportante dio su consentimiento (`consent_at` es obligatorio) y el receptor lo necesita para actuar.

## Evento de estado

El estado está **basado en eventos**: los receptores agregan Eventos de estado inmutables; el `status` del reporte es el estado del más reciente.

| Campo | Oblig. | Descripción |
|---|---|---|
| `event_id` | ✓ | UUID. |
| `report_id` | ✓ | |
| `sequence` | | Monótono por reporte, asignado por el receptor. Los consumidores DEBEN ordenar por este campo cuando esté presente. |
| `status` | ✓ | Ver ciclo de vida. |
| `previous_status` | | |
| `reason` | cuando `rejected`, `referred`, `withdrawn` | `{code, detail}` |
| `outcome` | cuando `resolved` | `{type, reference, reference_system, reference_privacy, detail, at}` |
| `note` | | Mensaje para el reportante; público salvo que `note_privacy` indique otra cosa. |
| `occurred_at` | ✓ | |
| `actor` | ✓ | `{type, id, name}`; `type`: `reporter` `client` `receiver` `agency` `contractor` `system` |
| `assigned_to`, `evidence`, `duplicate_of` | | `duplicate_of` DEBERÍA estar presente cuando `status = duplicate`; un receptor que sabe que un reporte es duplicado pero no conservó el original PUEDE omitirlo. *(0.2: ya no es obligatorio)* |

### Ciclo de vida

```
submitted → received → under_review → accepted → in_progress → resolved → closed
                │            │             │            │
                └────────────┴─────────────┴────────────┴──▶ rejected | duplicate | referred
submitted|received|under_review ──(reporter)──▶ withdrawn
```

| Estado | Significado |
|---|---|
| `submitted` | Creado por el cliente, aún sin acuse de recibo. |
| `received` | El receptor lo aceptó técnicamente (almacenado, válido). |
| `under_review` | Una persona o una regla está verificando la evidencia y la competencia. |
| `accepted` | Válido y accionable; se va a atender. |
| `in_progress` | Hay un trabajo u operativo en curso. |
| `resolved` | La acción terminó; `outcome` indica qué pasó. |
| `rejected` | No se atendió; `reason` indica por qué. |
| `duplicate` | Misma situación que `duplicate_of`. |
| `referred` | Remitido a otra entidad o jurisdicción. |
| `withdrawn` | Cancelado por el reportante. |
| `closed` | Final; no se esperan más eventos. |

Las transiciones son RECOMENDADAS, no obligatorias: los flujos de trabajo reales se saltan pasos. Los receptores NO DEBEN emitir un evento que pase de un estado terminal (`closed`) a uno no terminal; reabrir implica un nuevo reporte vinculado mediante `related_reports`.

### Resultados

`fixed` · `citation_issued` · `warning_issued` · `vehicle_towed` · `operation_scheduled` · `information_provided` · `no_action_needed` · `not_verifiable` · `statute_expired` · `duplicate_proceeding` · `other`

| Nuevo en 0.2 | Significado |
|---|---|
| `statute_expired` | El proceso terminó sin sanción porque venció el término legal (caducidad). Describe el desempeño de la autoridad, no la calidad del reporte. |
| `duplicate_proceeding` | El reporte se aceptó, pero ya existía una actuación por la misma conducta por otra vía. A diferencia del estado `duplicate`, ocurre después de la aceptación. |

Para los reportes de tránsito, `citation_issued` con una `reference` restringida (p. ej. un número de *comparendo*) cierra el ciclo que motivó RDS: el reportante sabe que su reporte tuvo efecto, y el feed público puede contabilizar las sanciones sin exponer a nadie.

### Códigos de motivo

`insufficient_evidence` · `out_of_jurisdiction` · `not_a_violation` · `not_reproducible` · `already_known` · `outside_time_window` · `invalid_location` · `abusive_content` · `privacy_violation` · `reporter_request` · `referred_to_other_agency` · `outside_program_scope` · `plate_unreadable` · `false_report` · `other`

| Nuevo en 0.2 | Significado |
|---|---|
| `outside_program_scope` | La situación es real y de la jurisdicción, e incluso puede ser una infracción, pero está fuera de lo que este programa receptor tramita (por ejemplo, una conducta que no está en su catálogo sancionable). No es `not_a_violation` ni `out_of_jurisdiction`. |
| `plate_unreadable` | La evidencia muestra la situación pero la placa no se puede leer. Se separa de `insufficient_evidence` porque es el único motivo sobre el que el reportante puede actuar la próxima vez. |
| `false_report` | El receptor determinó que el reporte se hizo de mala fe. `abusive_content` describe el contenido; `false_report`, la intención. Como puede acarrear consecuencias para el reportante, el `detail` y cualquier nota DEBERÍAN ser `restricted`, y quien publique NO DEBE vincularlo con un reportante en datos abiertos. |

Cuando un reporte es duplicado pero no se conservó el original, se usa `status: duplicate` sin `duplicate_of`; `rejected` con `already_known` sigue siendo correcto cuando el receptor no determinó que fuera un duplicado.

## Reporte público

La proyección de un Reporte que PUEDE publicarse como dato abierto. Su esquema prohíbe los datos del reportante, los sujetos (excepto `vehicle_class`), la evidencia original y las referencias restringidas. Ver [Privacidad](privacy).
