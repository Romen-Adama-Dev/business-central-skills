# Business Central Skills

[![Tests](https://github.com/Romen-Adama-Dev/business-central-skills/actions/workflows/tests.yml/badge.svg)](https://github.com/Romen-Adama-Dev/business-central-skills/actions/workflows/tests.yml)
[![Licencia: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[English](README.md)

Una skill de agente para **Microsoft Dynamics 365 Business Central** en Claude Code y Codex. Pídele que compruebe la firma de un evento en los símbolos locales, que revise un suscriptor de registro, que planifique un upgrade o que compile una app AL sin el editor. Un solo [SKILL.md](skills/business-central/SKILL.md) lleva cada petición a una guía concreta, y las herramientas se ejecutan en local, sin tenant ni credenciales.

Una segunda skill opcional, [bc-learn](skills/bc-learn/SKILL.md), enseña AL con once laboratorios pequeños agrupados por las seis áreas del examen MB-820.

## Instalación

Claude Code, desde el [marketplace de plugins](https://code.claude.com/docs/en/discover-plugins) de este repositorio:

```sh
claude plugin install business-central --marketplace Romen-Adama-Dev/business-central-skills
claude plugin install bc-learn@business-central-skills
```

[Codex](https://developers.openai.com/codex/skills/), con la [CLI skills](https://github.com/vercel-labs/skills) fijada en la versión con la que se probaron estos comandos:

```sh
npx --yes skills@1.12.2 add Romen-Adama-Dev/business-central-skills --skill business-central --agent codex --global --yes
npx --yes skills@1.12.2 add Romen-Adama-Dev/business-central-skills --skill bc-learn --agent codex --global --yes
```

El primer comando necesita una versión de Claude Code con `--marketplace`: la 2.1.302 lo acepta y la 2.1.220 responde `unknown option`. En ese caso ejecuta `claude plugin marketplace add Romen-Adama-Dev/business-central-skills` y después `claude plugin install business-central@business-central-skills`. La segunda línea de cada bloque es opcional. Necesitas Git y el cliente, además de Node.js para los comandos de Codex. En PowerShell puedes escribir `npx.cmd`. Cada comando instala solo la carpeta de esa skill, desde main, para tu usuario. Los comandos de Codex copian en `~/.agents/skills`, la carpeta que [Antigravity](https://antigravity.google/docs/skills) documenta también como ubicación compartida. En Windows, Antigravity IDE 2.5.5 encontró allí las dos skills tras reiniciarlo, en [una sesión](evals/results/2026-12-23-windows-colab.md#2-antigravity).

En una sesión nueva prueba `/business-central:business-central` en Claude o `$business-central` en Codex y pide «Ejecuta la demo local de pedidos incluida y dime qué cambiaría, sin enviar nada». Espera cuatro pedidos, solo A100 candidato y cero cambios.

Para actualizar Claude Code:

```sh
claude plugin marketplace update business-central-skills
claude plugin update business-central@business-central-skills
```

Los ejemplos de terminal siguientes usan un clon opcional y Python 3.10+.

Consulta la [última evaluación](evals/results/2026-12-22-v0.5.1.md), la [auditoría que la motivó](evals/results/audit-v0.5.md), la [comparación de 16 casos](evals/results/2026-12-22-v0.5.md), la [primera](evals/results/2026-12-21.md) y el [procedimiento](evals/run.md) para distinguir la medición de la prueba de instalación. Lo que se ejecutó en un Mac real está en las [comprobaciones en macOS](evals/results/2026-12-22-macos.md).

## Diagnóstico local

Ejemplos compilados con runtime 16.0 y símbolos de BC 28.5. También se compararon 27 entradas con BC 27.3. Desde el proyecto, usa la ruta de la skill instalada. Para Codex en Windows ejecuta `powershell -NoProfile -ExecutionPolicy Bypass -File "$HOME\.agents\skills\business-central\scripts\doctor.ps1"`, porque la política por defecto bloquea los scripts. En Linux o macOS ejecuta `sh "$HOME/.agents/skills/business-central/scripts/doctor.sh"`. Para Claude pide al agente que ejecute el diagnóstico del plugin activo. [Salidas y recuperación](evals/results/v0.5-doctor.md). El repositorio incluye, fuera de las skills instaladas, un [ejecutor de pruebas en contenedor](examples/local-tests/README.md) y un [tutor offline para Ollama](tools/README.md). El ejecutor nunca se ha ejecutado contra un contenedor. El tutor experimental se probó con [dos modelos en Mac](evals/results/2026-12-22-macos.md) y [otros dos en Colab](evals/results/2026-12-23-windows-colab.md). En Colab ambos correctores aprobaron 2/24 respuestas de Qwen y 0/24 de Gemma. La revisión manual elevó Qwen a 3/24. Desaconsejamos su uso sin supervisión.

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
