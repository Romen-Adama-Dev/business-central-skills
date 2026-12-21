# Business Central Skills

[English](README.md) · [Licencia MIT](LICENSE)

Skill para trabajar con Microsoft Dynamics 365 Business Central desde **Claude Code y Codex**. Puedes empezar con tu primera extensión AL, revisar código, comprobar símbolos, diseñar herramientas MCP y preparar automatizaciones recuperables.

## Instalación

Necesitas Git y Python 3.10 o posterior. Los scripts solo usan la biblioteca estándar.

```sh
git clone https://github.com/Romen-Adama-Dev/business-central-skills.git
cd business-central-skills
python install.py ~
```

Se instala en `~/.claude/skills/business-central` y `~/.agents/skills/business-central`. Para limitar la instalación a un proyecto sustituye `~` por su ruta. Puedes elegir un solo cliente con `--cliente codex` o `--cliente claude`. Si ya existe una copia, el instalador se detiene. Tras un `git pull`, repite con `--update` para sustituir la copia instalada; los cambios locales de esa copia se pierden, así que guárdalos antes.

Abre una sesión nueva y escribe `$business-central` en Codex o `/business-central` en Claude Code. Puedes pedir las explicaciones en castellano.

### Plugin local y descubrimiento

Probamos desde el clon la validación y la instalación del plugin con Claude Code 2.1.302 en un perfil temporal. Es una alternativa a la copia para Claude del instalador Python. El último comando detectó una sola skill, `business-central`, sin instalarla.

```sh
claude plugin validate .
claude plugin install business-central --marketplace ./
npx --yes skills add . --list
```

Consulta la [última evaluación comparativa](evals/results/2026-12-21-v0.3.md), la [primera](evals/results/2026-12-21.md) y el [procedimiento](evals/run.md) para distinguir la medición de la prueba de instalación.

## Prueba sin credenciales

```sh
python skills/business-central/scripts/preview_followups.py skills/business-central/assets/orders.json --environment demo --company sample --before 2026-03-10
```

De cuatro pedidos ficticios solo A100 cumple los criterios. Prueba a cambiar el corte al día 11. El script calcula una propuesta sin modificar registros ni enviar mensajes.

## Ideas para empezar

- «Nunca he programado en AL. Explícame cómo mostrar un campo de solo lectura en la ficha de cliente y comprobarlo en un sandbox».
- «Revisa este registro de ventas. Busca errores de transacción, permisos y duplicados durante la vista previa».
- «Compara una interfaz con una codeunit sencilla para calcular tarifas de transporte».
- «Inspecciona las herramientas MCP disponibles y dime qué puedo consultar con mis permisos. No modifiques datos».
- «Diseña una tarea diaria de seguimiento. Incluye aprobación, reintentos, concurrencia y recuperación si el destino deja de responder».

Antes de tocar páginas, informes, APIs o registro, repasa las [trampas comprobadas en proyectos reales](skills/business-central/references/pitfalls.md). Para compilar y probar sin VS Code, la [cadena de herramientas](skills/business-central/references/toolchain.md). Para eventos de registro, vista previa, bloqueos y reintentos, [transacciones](skills/business-central/references/transactions.md). También hay guías de [pruebas y depuración](skills/business-central/references/testing.md), [rendimiento](skills/business-central/references/performance.md) y un [ejemplo de upgrade](skills/business-central/references/upgrade.md) que compila.

Consulta la [guía de desarrollo en castellano](skills/business-central/references/desarrollo.md) y el [índice de módulos](skills/business-central/SKILL.md). Las guías avanzadas están en inglés.

## Herramientas AL

Las herramientas AL muestran los mensajes y la ayuda en inglés por defecto. Añade `--lang es` o `--idioma es` para verlos en español. Los alias funcionan en ambos idiomas. Los diagnósticos del compilador y los identificadores AL conservan su texto original. Mantén `al_cli.py` junto a los scripts.

```sh
python skills/business-central/scripts/al_ids.py ../mi-app --siguiente codeunit --cuantos 2 --lang es
python skills/business-central/scripts/al_simbolos.py campos "Sales Header" Quote --simbolos ../mi-app/.alpackages --lang es
python skills/business-central/scripts/al_simbolos.py controles "Customer Card" Name --simbolos ../mi-app/.alpackages --lang es
python skills/business-central/scripts/al_permisos.py ../mi-app --lang es
python skills/business-central/scripts/al_traducciones.py ../mi-app --lang es
python skills/business-central/scripts/al_compilar.py ../mi-app --lang es
```

Comprueba las sugerencias de IDs frente a otras apps y reservas. El lector selecciona la mayor versión disponible por editor y nombre. Para compilar necesitas alc y símbolos compatibles. La compilación normal deja una copia temporal con código, registro y paquete. Usa `--entrega` solo para generar archivos en el proyecto.

La conexión MCP, los permisos y la programación de tareas dependen de tu entorno. No se incluyen credenciales, servidores, paquetes de Microsoft ni acceso a empresas.

[Hoja de ruta](ROADMAP.md) · [Contribuir](CONTRIBUTING.md) · [Referencias](ACKNOWLEDGMENTS.md) · [Evaluaciones](evals/scenarios.md)
