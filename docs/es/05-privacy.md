---
title: Privacidad
slug: privacy
---

# Privacidad

Los reportes sobre una ciudad son reportes sobre personas: quién reportó, a quién se reportó, dónde estaban. RDS trata la privacidad como parte del modelo de datos, no como algo que se agrega al final.

## Clases de privacidad

Cada campo del [modelo de datos](data-model) tiene una clase:

| Clase | Quién puede recibirlo | Ejemplos |
|---|---|---|
| **public** | Cualquiera, incluido el feed de datos abiertos | categoría, ubicación aproximada, estado, tipo de resultado |
| **restricted** | El cliente y el receptor, con el fin de gestionar el reporte | descripción, originales de la evidencia, seudónimo del reportante, URL de callback, referencia del comparendo |
| **sensitive** | Solo el receptor, cuando lo necesite para actuar, con registro de accesos | placas, datos de contacto del reportante, cualquier dato que identifique a una persona |

Los campos con una propiedad `privacy` (`subjects[].privacy`, `evidence[].privacy`, `outcome.reference_privacy`, `note_privacy`) pueden fijarse en una clase *más* restrictiva que la predeterminada, nunca en una menos restrictiva.

## Reglas

1. **Minimización.** Los clientes DEBEN enviar solo lo que el receptor necesita para la categoría. Los receptores declaran los campos obligatorios por categoría en `GET /categories`.
2. **Reportantes seudónimos.** `reporter.id` NO DEBE ser un correo electrónico, un número de teléfono, un documento de identidad ni nada que el receptor pueda revertir a uno de ellos.
3. **Consentimiento para el contacto.** `reporter.contact` requiere `consent_at` y NO DEBE transmitirse a terceros.
4. **Sin datos sensibles en el feed público.** Los Reportes públicos se validan contra `public-report.json`, que prohíbe los datos del reportante, los sujetos (excepto `vehicle_class`), la evidencia original y las referencias restringidas.
5. **Solo medios anonimizados.** Solo pueden publicarse los medios de `public_url`, con rostros y placas difuminados.
6. **Reducción de precisión de la ubicación.** Cuando una ubicación podría revelar una vivienda o un lugar privado, los publicadores DEBEN ajustarla o redondearla y declarar `precision_m`. Los publicadores PUEDEN truncar `occurred_at` a la hora.
7. **Retención.** Los receptores DEBERÍAN eliminar los campos sensibles una vez cerrado el reporte y concluido cualquier proceso legal, y documentar su periodo de retención en `GET /jurisdiction`.
8. **Seguridad del reportante.** Los receptores NO DEBEN revelar la identidad del reportante a la parte reportada.

## Marcos legales

RDS no reemplaza la legislación local. Las implementaciones en Colombia deben cumplir la *Ley Estatutaria 1581 de 2012* (habeas data) y su reglamentación; en la Unión Europea, el RGPD (GDPR); en otros lugares, las normas aplicables. Las clases de privacidad están diseñadas para que ese cumplimiento sea más fácil de implementar y auditar.
