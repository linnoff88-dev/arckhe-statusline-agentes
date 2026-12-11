# Statusline Agentes

[![Statusline Agentes](capa/capa.png)](https://linnoff88-dev.github.io/arckhe-statusline-agentes/guia/es/)

[PT](README.md) · [EN](README.en.md) · **ES** · [Guía](https://linnoff88-dev.github.io/arckhe-statusline-agentes/guia/es/)

## Qué es

Consulta el contexto y los límites de Codex y Claude Code mientras trabajan. Al cerrar una tarea, comprueba qué se hizo, qué sigue, qué depende de tu respuesta y si puedes cerrar el terminal.

Cada barra usa los campos nativos de su agente. El aviso de cierre de Codex lee el mismo archivo que Claude usa mediante `hook-longrun`. Si Claude ya tiene una barra configurada, el kit la conserva.

## Empieza con tu IA

> Lee el proyecto Statusline Agentes, explica qué muestra la barra y comprueba si puedo usar la misma regla de cierre en Claude y en Codex. Antes de modificar archivos, dime qué piensas cambiar y espera mi autorización. Empieza con un perfil de prueba.

---

## Hoja de ruta

1. Consulta el proyecto, el modelo, el esfuerzo, el contexto y los límites en las barras de Codex y Claude Code.
2. Lee el aviso de cierre para saber cuál es el siguiente paso y cómo debes intervenir.
3. Edita la regla compartida y comprueba el formato en una sesión nueva de cada agente.

El [Playbook](PLAYBOOK.md) explica cómo instalar, probar y restaurar la configuración. El Playbook está en portugués. El kit está en este repositorio.

## Instalación técnica

Usa Linux, Python 3.11 o posterior, la CLI de Codex y, para la segunda barra, Claude Code. Elige el mismo archivo de reglas que ya usa Claude o sigue el [playbook](PLAYBOOK.md) para preparar la regla compartida. Desde la raíz de este kit, sustituye la ruta por la tuya.

```bash
python3 instalar.py --regra /caminho/para/avisos-terminal.md
python3 -m unittest discover -s tests -v
```

Si Codex te lo pide, revisa el hook con el comando `/hooks`. El instalador conserva los campos de la barra de Codex y el `statusLine` de Claude que ya estén definidos. Usa `--sem-claude` para configurar solo Codex.

El kit también incluye la skill `session-handoff` en `skills/`. El instalador la enlaza en `~/.claude/skills` y en `~/.agents/skills` (`--skills-codex` cambia la carpeta de Codex). Si ya existe una skill con ese nombre, se conserva. Usa `--sem-skill` para omitir su instalación.

## El proceso de principio a fin

1. 🧠 Ten a mano Python 3.11+, Codex CLI y la regla del repositorio `execucao-longa`. Si ya tienes una instalación de Claude que carga la regla desde otra ruta, elige un archivo común.
2. 🧠 Desde la raíz de este proyecto, ejecuta `python3 instalar.py --regra /caminho/para/avisos-terminal.md`. Pasa `--codex-home` con la ruta de la carpeta del perfil de Codex. El valor predeterminado es `~/.codex`. Pasa `--claude-home` con la ruta de la carpeta de configuración de Claude. El valor predeterminado es `CLAUDE_CONFIG_DIR` o `~/.claude`.
3. ⚙️ En Codex, el instalador configura la barra si el perfil todavía usa los valores predeterminados y registra un hook `SessionStart`. En Claude, escribe `statusLine` en `settings.json` si todavía no hay una barra configurada. Los enlaces que crea apuntan al código de este kit y a la regla compartida.
4. 🧠 En una instalación nueva, usa `/hooks` en Codex para revisar el nuevo hook y marcarlo como confiable. En la siguiente sesión interactiva de cada agente, comprueba que aparezcan la barra y el aviso de cierre.
5. 🤖 Ejecuta `python3 -m unittest discover -s tests -v` para probar el kit con un perfil temporal.
6. 🧠 Con la skill `session-handoff`, pide un "handoff" antes de limpiar la sesión. Guarda el resumen en `handoffs/history/` y el índice en `handoffs/latest.md`, y una nueva sesión de Claude o Codex retoma el trabajo desde ahí.

La barra se actualiza en la interfaz. Los avisos quedan en el historial de la sesión. En una tarea larga, puedes usar el archivo `CONTINUAR.md` de su propia carpeta para guardar el estado y retomarla más adelante.

El aviso de inactividad de la sesión queda fuera de este kit. Tras una hora de inactividad, la caché caduca y el aviso te recuerda que el handoff ya está guardado para que puedas retomar el trabajo con `/clear` y `/prime`. El aviso viene de `hook-longrun`, del proyecto [execucao-longa](https://github.com/linnoff88-dev/execucao-longa#sess%C3%A3o-parada-h%C3%A1-xh-o-cache-venceu--n%C3%A3o-%C3%A9-erro), y por ahora solo funciona en Claude Code. Instálalo desde ese proyecto.
