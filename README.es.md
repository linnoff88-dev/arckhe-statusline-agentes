# Statusline Agentes

[![Statusline Agentes](guia/assets/banner-es.jpg)](https://inematds.github.io/statusline-agentes/guia/es/)

[PT](README.md) · [EN](README.en.md) · **ES** · [Guía](https://inematds.github.io/statusline-agentes/guia/es/)

## Qué es

Consulta el contexto y los límites de Codex mientras trabaja. Al cerrar una tarea, descubre qué se hizo, qué viene después, qué depende de tu respuesta y si puedes cerrar el terminal.

La barra usa los campos nativos de Codex. El aviso lee el mismo archivo que Claude usa a través de `hook-longrun`. En Claude, la barra existente y el hook siguen dependiendo de su propia configuración.

## Empieza con tu IA

> Lee el proyecto Statusline Agentes, explica qué muestra la barra y comprueba si puedo usar la misma regla de cierre en Claude y en Codex. Antes de modificar archivos, dime qué piensas cambiar y espera mi autorización. Empieza con un perfil de prueba.

---

## Hoja de ruta

1. Consulta el proyecto, el modelo, el nivel de esfuerzo, el contexto y los límites en la barra de Codex.
2. Lee el aviso de cierre para saber cuál es el siguiente paso y cómo debes intervenir.
3. Edita la regla compartida y comprueba el formato en una sesión nueva de cada agente.

El [Playbook](PLAYBOOK.md) explica cómo instalar, probar y restaurar la configuración. El Playbook está en portugués. El kit está en este repositorio.

## Instalación técnica

Usa Linux, Python 3.11 o posterior y Codex CLI. Elige el mismo archivo de reglas que ya usa Claude o sigue el [Playbook](PLAYBOOK.md) para preparar la regla compartida. Desde la raíz del kit, sustituye la ruta del ejemplo por la tuya.

```bash
python3 instalar.py --regra /caminho/para/avisos-terminal.md
python3 -m unittest discover -s tests -v
```

Si Codex te lo pide, revisa el hook con el comando `/hooks`. El instalador conserva los campos de la barra que ya estén definidos.

## El proceso de principio a fin

1. 🧠 Ten a mano Python 3.11+, Codex CLI y la regla del repositorio `execucao-longa`. Si ya tienes una instalación de Claude que carga la regla desde otra ruta, elige un archivo común.
2. 🧠 Desde la raíz de este proyecto, ejecuta `python3 instalar.py --regra /caminho/para/avisos-terminal.md`. Usa `--codex-home` para indicar la carpeta del perfil. El valor predeterminado es `~/.codex`.
3. ⚙️ El instalador configura la barra si el perfil aún usa los valores predeterminados y registra un hook `SessionStart`. Los enlaces que crea apuntan al código de este repositorio y a la regla compartida.
4. 🧠 En una instalación nueva, usa `/hooks` en Codex para revisar y marcar el nuevo hook como de confianza. En la siguiente sesión interactiva, comprueba la barra y el bloque de cierre.
5. 🤖 Ejecuta `python3 -m unittest discover -s tests -v` para probar el kit con un perfil temporal.

La barra se actualiza en la interfaz. Los avisos quedan en el historial de la sesión. En una tarea larga, puedes usar el archivo `CONTINUAR.md` de su propia carpeta para guardar el estado y retomarla más adelante.
