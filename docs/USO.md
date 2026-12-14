# Cómo se usa, paso a paso

Para ver cómo queda antes de empezar: [la demo en vivo](https://claude.ai/artifact/NhkeXK4fUxAAvbFRFoaten). Para ver un caso entero, con entrada, conversación, las dos pasadas y el resultado: [ejemplo de Marta y Hugo](../examples/marta-y-hugo/README.md).

## 1. Prepara tus cosas (10 minutos)

### El chat de WhatsApp
Tiene que ser el chat de los dos, no un grupo.

- **iPhone:** abre el chat → toca su nombre arriba → baja hasta **Exportar chat** → **Sin archivos**. Te da un `.zip`; dentro está `_chat.txt`.
- **Android:** abre el chat → **⋮** → **Más** → **Exportar chat** → **Sin archivos**. Te da un `.txt`.

"Sin archivos" hace que pese poco y no incluya vuestras fotos privadas: solo el texto.

### Las fotos
Una carpeta con una subcarpeta por momento, nombrada **`lugar mes`**:

```
Wrapped/
├── nieve enero/
├── san valentin febrero/
├── lisboa abril/
├── playa agosto/
└── ...
```

- Entre 2 y 8 fotos por carpeta, unas 20–60 en total.
- Mejor **originales** de la galería que fotos reenviadas por WhatsApp, porque estas pierden calidad, fecha y ubicación.
- Pon al menos una foto de los dos en cada carpeta y una muy buena para el final.
- Las fotos HEIC del iPhone valen.

### Extras (opcional)
- **Gastos:** export de Tricount (CSV o Excel), extracto de Revolut o Splitwise, o el CSV de la cuenta conjunta del banco. Salen el total, en qué se os fue el dinero y el gasto más gordo.
- **Datos a mano:** cosas que no están en el chat ("9 mercadillos este año", "nos dormimos con un podcast el 83 % de las noches"). Salen tal cual.
- **Una canción** para el botón de banda sonora y **la dedicatoria** final.

## 2. Pídeselo a tu agente

Con la skill instalada (ver [instalación](INSTALACION.md)), basta con decirlo con tus palabras:

> Quiero hacer un wrapped de pareja para mi novia con nuestro chat de WhatsApp.

> Hazme un resumen del año con mi pareja, te paso el chat y las fotos.

> Make a couple wrapped for my boyfriend from our WhatsApp chat.

Si ya lo tienes todo, puedes darlo de golpe:

> Quiero un wrapped de pareja. El chat es `_chat.txt`, las fotos están en la carpeta `Wrapped/` y el Tricount en `tricount.csv`. Es sorpresa, para Navidad.

## 3. La conversación (te pregunta lo que falte, de una en una)

Un ejemplo resumido de cómo va:

> **Agente:** Para empezar necesito el chat de WhatsApp exportado sin archivos. ¿Tienes iPhone o Android?
>
> **Tú:** iPhone. *(adjuntas `_chat.txt`)*
>
> **Agente:** En el chat salen «Hugo 🐻» y «Marta ✨». ¿Quién eres tú y cómo queréis llamaros en el Wrapped?
>
> **Tú:** Yo soy Hugo. Ponnos Hugo y Marta.
>
> **Agente:** ¿Lo hacemos de 2026 o desde vuestro primer mensaje (3 de octubre de 2024)?
>
> **Tú:** De 2026, pero con una historia de cómo empezó.
>
> **Agente:** Os propongo enseñar vuestros tres primeros mensajes: «Hola! Eres la del concierto del sábado?»… ¿Puedo usarlos?
>
> **Tú:** Sí, esos sí.

Después te pregunta por:
- las fotos y los viajes;
- los datos a mano y los gastos;
- el próximo viaje, para la cuenta atrás;
- la canción, la dedicatoria y el estilo;
- si es sorpresa.

Antes de montarlo te lo resume todo para que lo confirmes.

**Privacidad:** ninguna frase del chat sale en el Wrapped sin que la apruebes, y si hay épocas delicadas (una pérdida, una ruptura…) las deja fuera.

## 4. Lo que hace por dentro

1. **Analiza el chat** con un script: mensajes por persona, por mes, por hora y por día de la semana, récords, rachas, emojis, palabras, «te quiero», risas, quién da los buenos días, tiempos de respuesta…
2. **Mira tus fotos** en hojas de contacto numeradas, elige las mejores y ajusta el encuadre de cada una para que no se corte a nadie.
3. **Escribe los textos** en el idioma de vuestro chat, en tono romántico y con humor, y monta un quiz con datos que no han salido antes.
4. **Construye la página** y saca capturas de cada historia en dos tamaños de móvil para corregir encuadres, contraste y solapes.

## 5. Lo que te entrega

- **Una carpeta `index.html` + `img/`:** ábrela en cualquier navegador, súbela a tu web o mándala comprimida.
- **Un enlace de Claude**, si usas Claude: un artefacto privado que puedes compartir desde su página.

**Cómo se ve:**
- **En el móvil**, a pantalla completa. Se toca la derecha para avanzar, la izquierda para volver, y manteniendo pulsado se pausa.
- **En la tele**, duplicando la pantalla del móvil (AirPlay o Chromecast) o en modo horizontal.

**La canción:** por derechos de autor no va dentro. Hay un botón que la abre en Spotify ("dale play y vuelve aquí") y una melodía original de fondo con botón de silencio.

## Coste aproximado

Con un chat de unos 67.000 mensajes, 13 fotos y un Tricount: **≈ 385.000 tokens y ≈ 27 minutos** usando Opus para el contenido y Fable para el diseño. El tamaño del chat apenas cambia el coste, porque lo procesa un script; lo que más pesa son las rondas de capturas.

## Problemas típicos

| Problema | Solución |
|---|---|
| "Es un chat de grupo" | Exporta el chat individual con tu pareja |
| Faltan las llamadas | Android no las incluye en el export; esas estadísticas no salen |
| Fotos sin fecha ni lugar | Normal si se reenviaron; por eso las carpetas llevan `lugar mes` |
| Huecos en el chat | WhatsApp a veces corta los chats muy largos; el agente te avisa |
| No hay capturas automáticas | Abre `index.html` en el navegador a 360 y 430 px de ancho y revisa a mano |
