# Decisiones y pruebas por área

## Registro de documentos y eventos

Busca dónde se publica el evento y qué cambios ya están persistidos. Confirma la firma, los parámetros var y el contexto de la transacción. Si el requisito cubre API y colas, reproduce el flujo sin abrir la página. Evita depender de OnAction para una regla de negocio común.

Para una notificación al registrar una venta, distingue envío parcial, factura, abono y vista previa. Si el publicador proporciona PreviewMode, sal durante la simulación. Respeta CommitIsSuppressed y evita COMMIT en el suscriptor. Guarda el trabajo pendiente dentro de la transacción y procesa el envío después, con una clave estable por empresa, documento registrado y operación. Prueba que un error posterior revierte el trabajo pendiente y que un reintento no duplica el envío. Usa IsHandled solo si asumes toda la lógica que omites.

## Datos y rendimiento

- Para cambiar un valor revisa OnValidate, las relaciones y los efectos del orden de Validate. Decide explícitamente si Insert o Modify debe ejecutar OnInsert u OnModify. Prueba también una entrada inválida.
- Limita el conjunto con SetRange o SetFilter antes de leer. Usa FindFirst para una fila, FindSet para recorrer y FindSet(true) cuando vayas a actualizar el conjunto. Revisa las claves y evita consultas repetidas dentro del bucle. Calcula FlowFields necesarios antes de consumirlos en lógica AL.
- Clasifica los campos nuevos, define Caption y ToolTip según el proyecto y conserva las traducciones. Verifica permisos con un usuario funcional sin SUPER.

## Evolución del esquema

Mantén IDs y tipos publicados. Para sustituir un campo, añade el destino, marca el antiguo como Pending con motivo y versión, y migra los datos en una codeunit de upgrade. Comprueba el ámbito del Upgrade Tag por empresa o base de datos. Marca el paso al terminar correctamente. Prueba instalación limpia, actualización desde la versión anterior con datos, reejecución y una segunda empresa. Verifica recuentos y excepciones. Evita ForceSync en entornos con datos que deban conservarse.

## API y servicios

Antes de editar identifica consumidor, versión, entidad, clave y respuesta esperada. Para una API nueva considera SystemId como ODataKeyFields y conserva los nombres de propiedades publicados. Separa autenticación, permisos sobre objetos y acceso a datos por empresa. Valida entradas también en la capa de negocio. Usa SecretText donde lo admita el runtime y evita registrar credenciales, documentos personales o cuerpos completos.

Prueba duplicados, acceso denegado, empresa incorrecta, conflicto de concurrencia y timeout después de una operación aceptada. Antes de reintentar una escritura, comprueba su idempotencia. Limita los reintentos y registra un identificador de correlación.

## Informes

Compara el dataset con el diseño activo. Si los datos ya son erróneos en el dataset, revisa DataItemLink, filtros y cardinalidad. Si son correctos, revisa grupos, expresiones, visibilidad y saltos de página. Para Word comprueba los controles de contenido y el mapeo XML. Para RDLC comprueba ámbitos de agregación e imágenes. Genera una muestra vacía, una de una línea y otra multipágina. Verifica totales, idioma, márgenes y zonas de firma en el PDF final.

## Pruebas AL

Sigue la librería de tests existente. En una codeunit de Subtype = Test, prepara registros aislados, ejecuta la operación pública y vuelve a leer los resultados desde la base de datos. Usa asserterror para el fallo esperado y comprueba su causa. Registra los handlers requeridos y verifica que se ejecutan. Para pruebas manuales deja anotados versión, datos sintéticos, pasos, resultado esperado y resultado observado.
