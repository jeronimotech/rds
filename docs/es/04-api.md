---
title: API
slug: api
---

# API

Contrato legible por máquina: [`openapi/0.1/rds.yaml`](/openapi/0.1/rds.yaml) (OpenAPI 3.1).

RDS define tres interfaces. Un receptor implementa las que correspondan a sus [niveles de conformidad](overview#niveles-de-conformidad).

## Reglas comunes

- **Transporte:** solo HTTPS. Cuerpos JSON, `Content-Type: application/json`.
- **Versionamiento:** el encabezado de solicitud `RDS-Version: 0.1` selecciona la versión. Los receptores DEBEN devolver la versión servida en el encabezado de respuesta `RDS-Version` y DEBEN rechazar las versiones no soportadas con `406`. PUEDEN servirse varias versiones a la vez.
- **URL base:** los receptores publican una URL base por jurisdicción, p. ej. `https://reports.example.gov/rds`.
- **Autenticación:** las llamadas a la API de recepción se autentican con credenciales de cliente OAuth 2.0 (`Authorization: Bearer <token>`); cada cliente tiene un `client_id` registrado. La API de feed público PUEDE ser anónima.
- **Errores:** detalles de problema según [RFC 9457](https://www.rfc-editor.org/rfc/rfc9457) (`application/problem+json`) con un arreglo `errors` de `{path, message}` para los fallos de validación.
- **Paginación:** basada en cursor. Las respuestas incluyen `links.next` hasta la última página.
- **Filtros de tiempo:** `since` / `until` son marcas de tiempo RFC 3339, inclusiva / exclusiva.

## 1. API de recepción (cliente → receptor)

| Método | Ruta | Descripción |
|---|---|---|
| `GET` | `/jurisdiction` | Metadatos de la jurisdicción: `jurisdiction_id`, nombre, límite (GeoJSON), `rds_versions` soportadas, contacto, términos. |
| `GET` | `/categories` | Categorías que acepta este receptor: códigos RDS, `local_code`, referencias normativas, campos obligatorios por categoría. |
| `POST` | `/reports` | Envía un Reporte. **Idempotente por `id`**: reenviar el mismo `id` con el mismo cuerpo devuelve `200` y el reporte almacenado; un cuerpo distinto devuelve `409`. Los reportes nuevos devuelven `201` con `Location`. |
| `GET` | `/reports/{id}` | Estado actual de un reporte enviado por este cliente. |
| `GET` | `/reports?since=&status=&category=` | Reportes enviados por este cliente, para conciliación. |
| `POST` | `/reports/{id}/evidence` | Agrega Evidencia después del envío (`multipart/form-data` con el archivo y el JSON de la Evidencia, o JSON con `url`). Los receptores DEBEN verificar `sha256`. |
| `GET` | `/reports/{id}/events` | Los Eventos de estado del reporte, ordenados por `sequence`. |
| `POST` | `/reports/{id}/events` | Eventos originados por el cliente. En 0.1 solo se permite `withdrawn`. |

Los receptores DEBEN devolver `422` cuando un reporte es JSON válido pero está fuera de su competencia (`out_of_jurisdiction`, categoría no soportada), con el código de motivo en los detalles del problema.

## 2. Webhooks (receptor → cliente)

Cuando un reporte tiene `callback_url`, el receptor DEBE hacer `POST` de cada nuevo Evento de estado a esa URL.

```
POST {callback_url}
Content-Type: application/json
RDS-Version: 0.1
RDS-Event-Id: c1d2e3f4-a5b6-4c7d-8e9f-0a1b2c3d4e5f
RDS-Timestamp: 1765122072
RDS-Signature: v1=5257a869e7ecebeda32affa62cdca3fa51cad7e77a0e56ff536d0ce8e108d8bd

{ ...Status Event... }
```

- **Firma:** `v1=` + HMAC-SHA256 en hexadecimal de `"{RDS-Timestamp}.{raw body}"` con el secreto compartido en el registro del cliente. Los clientes DEBEN verificarla y DEBERÍAN rechazar marcas de tiempo con más de 5 minutos de antigüedad.
- **Entrega:** al menos una vez. Los clientes DEBEN eliminar duplicados por `RDS-Event-Id` y responder `2xx` rápidamente. Los receptores reintentan con retroceso exponencial durante al menos 24 horas.
- **Orden:** no se garantiza en tránsito; se usa `sequence`.

## 3. API de feed público (receptor/publicador → cualquiera)

| Método | Ruta | Descripción |
|---|---|---|
| `GET` | `/feed/reports` | Reportes públicos paginados. Filtros: `since`, `until`, `updated_since`, `category` (coincidencia por prefijo: `traffic.parking` incluye sus hijos), `status`, `bbox=minLon,minLat,maxLon,maxLat`. |
| `GET` | `/feed/reports.geojson` | Lo mismo, como una FeatureCollection GeoJSON cuyas `properties` de cada feature son Reportes públicos sin `location`. |
| `GET` | `/feed/stats` | Agregados: conteos por categoría, estado, resultado y periodo. |

Las respuestas del feed público llevan `license` (URL de la licencia de los datos) y `last_updated`. Los receptores DEBERÍAN publicar bajo una licencia abierta (p. ej. CC BY 4.0 u ODbL).

## Envoltorio de respuesta

```json
{
  "rds_version": "0.1",
  "data": [ ... ],
  "links": { "next": "https://reports.example.gov/rds/feed/reports?cursor=eyJ..." },
  "last_updated": "2026-12-07T15:00:00Z",
  "license": "https://creativecommons.org/licenses/by/4.0/"
}
```

Los objetos individuales se devuelven en `data` como un objeto.
