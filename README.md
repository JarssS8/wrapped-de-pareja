# Wrapped de pareja 🧡

Convierte vuestro chat de WhatsApp y vuestras fotos en un **"Wrapped" del año en historias**, al estilo de los resúmenes anuales: estadísticas del chat, premios de broma, un quiz, un mapa con vuestros viajes, una foto de cada mes y una dedicatoria final. Sale como **una página web** (`index.html` + `img/`) que se abre en cualquier navegador y, si usas Claude, también como artefacto para compartir con un enlace.

*Turn your WhatsApp chat and photos into a Spotify-Wrapped-style "year in review" for your partner. Works with any AI agent that can run Python (Claude, Claude Code, Codex, Cursor…). Spanish and English chats.*

### 👉 [Ver la demo en vivo](https://claude.ai/artifact/NhkeXK4fUxAAvbFRFoaten)

[![Ejemplo con una pareja inventada](docs/preview.jpg)](https://claude.ai/artifact/NhkeXK4fUxAAvbFRFoaten)

<sub>Demo hecha con la skill para una pareja inventada (Marta y Hugo), un chat generado y fotos de stock de Unsplash. Toca la derecha para avanzar, la izquierda para volver y mantén pulsado para pausar.</sub>

**Guías:** [Cómo se usa, paso a paso](docs/USO.md) · [Instalación en cada herramienta](docs/INSTALACION.md) · [Ejemplo completo: Marta y Hugo](examples/marta-y-hugo/README.md)

## Índice

- [Qué necesitas](#qué-necesitas)
- [Instalación](#instalación)
  - [En Claude (claude.ai, app de escritorio o móvil)](#en-claude-claudeai-app-de-escritorio-o-móvil)
  - [En Claude Code, Codex, Cursor, Gemini CLI y otros agentes](#en-claude-code-codex-cursor-gemini-cli-y-otros-agentes)
  - [Manual](#manual)
- [Para el mejor resultado: dos modelos](#para-el-mejor-resultado-dos-modelos)
- [Privacidad](#privacidad)
- [Qué incluye](#qué-incluye)
- [Créditos y licencias](#créditos-y-licencias)
- Más: [Cómo se usa](docs/USO.md) · [Instalación detallada](docs/INSTALACION.md) · [Ejemplo de Marta y Hugo](examples/marta-y-hugo/README.md)

## Qué necesitas

| | |
|---|---|
| **Obligatorio** | El chat de WhatsApp exportado *sin archivos* (`_chat.txt`) y una carpeta de fotos con subcarpetas tipo `roma marzo`, `playa agosto` |
| **Opcional** | Gastos de pareja (Tricount, Revolut, Splitwise o el CSV del banco), datos a mano ("9 mercadillos este año"), una canción, la dedicatoria |
| **Agente** | Cualquier agente de IA que ejecute Python 3.10+ y pueda ver imágenes |

Si te falta algo, la skill te lo pide paso a paso, de una en una, con instrucciones para exportarlo.

## Instalación

### En Claude (claude.ai, app de escritorio o móvil)
1. Descarga `wrapped-de-pareja.zip` desde **[Releases](../../releases)**.
2. Activa **Configuración → Capacidades → Crear y editar archivos** (ejecución de código).
3. Ve a **Personalizar → Skills → + → Crear skill → Subir una skill** y sube el zip.
4. Abre un chat nuevo y escribe: *"Quiero hacer un wrapped de pareja"*.

### En Claude Code, Codex, Cursor, Gemini CLI y otros agentes
```bash
npx skills add JarssS8/wrapped-de-pareja
```
El instalador detecta tus agentes y copia la skill donde toca. Añade `-g` para instalarla para todos tus proyectos.

### Manual
Copia la carpeta `skills/wrapped-de-pareja/` a la carpeta de skills de tu agente (por ejemplo `~/.claude/skills/` en Claude Code).

## Para el mejor resultado: dos modelos

El original se hizo en dos pasadas y la skill lo recomienda igual:

| Pasada | Mejor opción | Si no la tienes |
|---|---|---|
| 1. Contenido: preguntas, análisis del chat, datos, fotos, textos | **Claude Opus** | el modelo más potente que tengas |
| 2. Diseño: capturas, encuadres, ritmo, animación | **Claude Fable** + skill *taste* (`npx skills add Leonxlnx/taste-skill`) | el mejor modelo de diseño que tengas + `references/design.md` |

En el plan gratuito de Claude funciona con Sonnet, en varias sesiones y con un acabado más sencillo.

**Coste de referencia** (prueba con un chat de unos 67.000 mensajes, 13 fotos y un Tricount): unos **385.000 tokens** y unos **27 minutos**. Opus: 174k tokens y 4 min. Fable: 210k tokens y 23 min, casi todo en capturas de pantalla.

## Privacidad

- Todo el análisis se hace en tu máquina o en el entorno de tu agente: la skill no sube el chat a ningún sitio.
- **Ninguna frase del chat aparece sin tu aprobación**, una a una, y nunca de épocas delicadas.
- Quita teléfonos, IBAN y números de tarjeta de lo que se muestra.
- El Wrapped que generas es tuyo: compártelo solo con quien quieras.

## Qué incluye

```
skills/wrapped-de-pareja/
├── SKILL.md              instrucciones para el agente
├── scripts/              análisis del chat, fotos, gastos, construcción y capturas
├── assets/               plantilla de historias, mapa, tipografías
├── references/           preguntas, diseño, privacidad, flujo, fuentes de datos
└── examples/demo/        pareja inventada para probarla de principio a fin
```

Para probarla sin datos reales: `bash skills/wrapped-de-pareja/examples/demo/run_demo.sh`

## Créditos y licencias
- Código y textos: MIT, © 2026 Adrián Corral.
- Tipografías Archivo, Fraunces y Caveat: SIL Open Font License.
- Contornos de países: Natural Earth vía `world-atlas` (ISC).
- Fotos del ejemplo: Unsplash (licencia Unsplash).
- La música nunca se incluye: la canción va como enlace y la melodía de fondo es original, generada en la propia página.
