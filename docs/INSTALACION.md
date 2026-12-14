# Instalación

La skill es una carpeta con un `SKILL.md`, scripts de Python y plantillas. Funciona con cualquier agente que ejecute **Python 3.10+** y pueda **ver imágenes**.

## Claude (claude.ai, app de escritorio o móvil)

Vale para todos los planes, incluido el gratuito.

1. Descarga **`wrapped-de-pareja.zip`** de la última [Release](../../../releases/latest).
2. En **Configuración → Capacidades**, activa **Crear y editar archivos** (ejecución de código).
3. Ve a **Personalizar → Skills → + → Crear skill → Subir una skill** y elige el zip.
4. Abre un chat nuevo: *"Quiero hacer un wrapped de pareja"*.

**Modelos:**
- **Opus** para el contenido y **Fable** para el diseño dan el mejor resultado.
- **Pro:** Fable se paga con créditos de uso.
- **Max:** Fable va incluido.
- **Gratuito:** solo hay Sonnet. Funciona, pero con un acabado más sencillo y probablemente en varias sesiones.

## Claude Code

```bash
npx skills add JarssS8/wrapped-de-pareja -a claude-code -g
```

O a mano:

```bash
git clone https://github.com/JarssS8/wrapped-de-pareja
cp -r wrapped-de-pareja/skills/wrapped-de-pareja ~/.claude/skills/
```

Luego, en cualquier carpeta con tu chat y tus fotos:

```bash
claude "Quiero hacer un wrapped de pareja con _chat.txt y la carpeta Wrapped/"
```

## Codex, Cursor, Gemini CLI, OpenCode y otros

```bash
npx skills add JarssS8/wrapped-de-pareja
```

El instalador detecta qué agentes tienes y te deja elegir. Opciones útiles:
- `-g`: instalación global, no solo para este proyecto.
- `-a codex`, `-a cursor`, `-a gemini-cli`…: instala solo en ese agente.

Si tu agente no tiene Fable, la skill lo avisa y usa la guía de diseño incluida (`references/design.md`).

## Dependencias

La skill las instala o las pide cuando hacen falta. Para instalarlas a mano:

```bash
pip install pillow emoji                     # obligatorias
pip install pillow-heif openpyxl             # fotos HEIC del iPhone / gastos en .xlsx
pip install playwright && python3 -m playwright install chromium   # capturas automáticas
```

Sin Playwright también funciona: revisas `index.html` en el navegador a mano.

## Diseño aún mejor (recomendado)

```bash
npx skills add Leonxlnx/taste-skill
```

Es la skill de diseño que usó Fable para el Wrapped original.

## Probarla sin datos reales

```bash
bash skills/wrapped-de-pareja/examples/demo/run_demo.sh
```

Genera una pareja inventada con chat, fotos dibujadas y gastos, y construye su Wrapped de principio a fin.
