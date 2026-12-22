# Business Central Skills

Claude Code · [marketplace](https://code.claude.com/docs/en/discover-plugins)

```sh
claude plugin install business-central --marketplace Romen-Adama-Dev/business-central-skills
```

[Codex](https://developers.openai.com/codex/skills/) · [skills CLI](https://github.com/vercel-labs/skills)

```sh
npx --yes skills add Romen-Adama-Dev/business-central-skills --skill business-central --agent codex --global --yes
```

Elige uno. Necesitas Git y el cliente instalado, además de Node.js con npx para Codex. En PowerShell puedes usar `npx.cmd`. Ambos comandos instalan desde main para tu usuario. Evita duplicar una copia manual. [English](README.md) · [MIT](LICENSE)

En una sesión nueva prueba `/business-central:business-central` en Claude o `$business-central` en Codex y pide «Ejecuta la demo local de pedidos incluida y dime qué cambiaría, sin enviar nada». El agente debe encontrar la carpeta de la skill instalada. Espera cuatro pedidos, solo A100 candidato y cero cambios.

Para actualizar Claude Code:

```sh
claude plugin marketplace update business-central-skills
claude plugin update business-central@business-central-skills
```

Los ejemplos de terminal siguientes usan un clon opcional y Python 3.10+.

Consulta la [última evaluación comparativa](evals/results/2026-12-22-v0.5.md), la [primera](evals/results/2026-12-21.md) y el [procedimiento](evals/run.md) para distinguir la medición de la prueba de instalación.

## Diagnóstico local

Ejemplos compilados con runtime 16.0 y símbolos de BC 28.5. También se compararon 27 entradas con BC 27.3. Desde el proyecto, usa la ruta de la skill instalada. En PowerShell ejecuta `& "$HOME/.agents/skills/business-central/scripts/doctor.ps1"` para Codex. En Linux o macOS ejecuta `sh "$HOME/.agents/skills/business-central/scripts/doctor.sh"`. Para Claude pide al agente que ejecute el diagnóstico del plugin activo. [Salidas y recuperación](evals/results/v0.5-doctor.md). El ejecutor de contenedores es experimental y puede publicar solo en el laboratorio local marcado para ello.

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
