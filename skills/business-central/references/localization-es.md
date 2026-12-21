# España · puntos de integración

Para extensiones AL con runtime 16.0, estas son pruebas de diseño. La aplicabilidad legal, las fechas, el formato y los servicios habilitados se validan para cada obligado y periodo. Consulta los esquemas vigentes antes de cambiar un adaptador. No deduzcas la obligación a partir del idioma de la interfaz.

| Flujo | Qué comprobar en una extensión | Prueba ficticia |
| --- | --- | --- |
| [SII del IVA · AEAT](https://sede.agenciatributaria.gob.es/Sede/iva/suministro-inmediato-informacion/informacion-general.html) | Distingue el asiento del libro electrónico del envío de una factura al receptor. Reconcilia identificador, fecha de registro y respuesta por registro. | Un lote contiene una aceptación y un rechazo. Repara solo el rechazado. |
| [Sistemas de facturación y VERI*FACTU · AEAT](https://sede.agenciatributaria.gob.es/Sede/iva/sistemas-informaticos-facturacion-verifactu/cuestiones-generales/modalidades-cumplimiento-obligaciones.html) | Confirma modalidad y alcance antes de activar la remisión. Separa generación del registro, envío y conservación de la respuesta. | Simula una desconexión después del envío. Comprueba el resultado antes de repetir. |
| [SII del IGIC · Agencia Tributaria Canaria](https://www3.gobiernodecanarias.org/tributos/atc/es/web/agencia-tributaria-canaria/w/suministro-inmediato-de-informacion-del-igic-sii) | Selecciona reglas, claves de impuesto, esquema y destino propios del IGIC. Evita reutilizar por defecto la configuración del IVA. | Con documentos equivalentes comprueba por separado bases, cuotas y destino de ambos circuitos. |
| [Factura electrónica · Facturae](https://www.facturae.gob.es/formato/ultima-version) | Confirma el formato que admite el receptor. Para Facturae valida contra el XSD de esa versión y acuerda el canal de entrega. | Comprueba redondeo por línea, total, rectificación y rechazo por versión incorrecta. |

Usa dobles de prueba sin certificados reales. No incluyas identificadores fiscales, XML reales ni secretos en trazas o respuestas del agente.
