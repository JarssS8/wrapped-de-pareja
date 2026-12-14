# Ejemplo completo: el Wrapped de Marta y Hugo

Un caso de uso real de principio a fin, con una pareja **inventada**: un chat generado, gastos inventados y fotos de stock. Es la misma prueba con la que se midió el coste de la skill.

👉 **Resultado:** [demo en vivo](https://claude.ai/artifact/NhkeXK4fUxAAvbFRFoaten), o abre [`salida/wrapped/index.html`](salida/wrapped/index.html) en tu navegador después de clonar el repo.

---

## 1. Lo que preparó "Hugo"

```
entrada/
├── _chat.txt               (se genera con generar_chat.py: ~67.000 mensajes, oct 2024 → dic 2026)
├── fotos/                  13 fotos en 11 carpetas "lugar mes" (ver créditos abajo)
│   ├── sierra nevada enero/
│   ├── madrid san valentin febrero/
│   ├── capadocia abril/
│   ├── venecia junio/      (2 fotos)
│   ├── lago de sanabria julio/   (2 fotos)
│   └── …
├── tricount.csv            14 gastos de los viajes
└── respuestas_usuario.md   lo que Hugo contestaría a las preguntas de la skill
```

Para regenerar el chat inventado: `cd entrada && python3 generar_chat.py`. Crea `_chat.txt` y un `tricount_generado.csv` igual que `tricount.csv`.

Las fotos no van en el repo porque pesan unos 40 MB, pero están en Unsplash (créditos al final). Ponlas en `entrada/fotos/` con esas carpetas o usa las tuyas.

## 2. Lo que escribió para empezar

> Quiero hacer un wrapped de pareja para Marta. El chat es `_chat.txt`, las fotos están en `fotos/` y el Tricount en `tricount.csv`. Es sorpresa.

En una conversación real, la skill hace las preguntas que falten **de una en una**. En esta prueba las respuestas estaban en [`respuestas_usuario.md`](entrada/respuestas_usuario.md):

| Pregunta de la skill | Respuesta de Hugo |
|---|---|
| ¿Quién es quién en el chat? | «Hugo 🐻» soy yo, «Marta ✨» es ella |
| ¿Solo 2026 o desde el principio? | 2026, con una historia de cómo empezó |
| ¿Cómo os conocisteis? | En un concierto; ella le pisó |
| ¿Puedo enseñar vuestros primeros mensajes? | Sí, solo los 3 primeros |
| Viajes de cada carpeta | Sierra Nevada, San Valentín, Picos, Capadocia, Asturias, Venecia, Sanabria, Cádiz, Lisboa, Étretat, camper por Galicia |
| ¿Datos que no salgan del chat? | «12 cafés de domingo en el mismo bar», «4 plantas adoptadas y 3 siguen vivas» |
| ¿Próximo viaje? | Japón, 15 de abril de 2027 |
| ¿Canción? | Hasta la raíz, de Natalia Lafourcade |
| ¿Dedicatoria? | «Gracias por este año, Martita. Por todos los que vienen.» |
| ¿Estilo? | El original |

Las preguntas que el fichero no respondía (la ciudad de casa, si había épocas delicadas) el agente las decidió y las dejó anotadas en [`intake.json`](salida/intake.json) con `_assumed`.

## 3. Pasada 1: contenido, con Claude Opus

El agente siguió el `SKILL.md`:

1. **Analizó el chat** con `analyze_whatsapp.py`. Resultado: 2 personas (no es un grupo), 43.356 mensajes en 2026, hora punta a las 12, nada que excluir.
2. **Leyó los gastos** con `expenses.py`: total, categorías y el gasto más gordo.
3. **Miró las fotos** en una hoja de contacto numerada y eligió cada una con su punto de enfoque:

![Hoja de fotos numerada que mira el agente](img/1-hoja-de-fotos.jpg)

4. **Escribió los textos** con la voz de la pareja y un quiz de 4 preguntas con datos que no salen en ninguna otra historia.
5. **Construyó** el Wrapped con `build.py`. Este paso se niega a terminar si queda algo sin elegir o alguna frase del chat sin aprobar.

Resultado: [`HANDOFF_PASS1.md`](salida/HANDOFF_PASS1.md) y 31 historias.

## 4. Pasada 2: diseño, con Claude Fable y la skill *taste*

El segundo agente sacó capturas de **cada historia a 360 y 430 px**, las miró y corrigió lo que fallaba, en 4 rondas:

| Problema que vio | Arreglo |
|---|---|
| La nube de 18 palabras se montaba sobre el título | La dejó en 8 palabras |
| En julio, la foto cortaba a la pareja | Cambió de arcos a postales y reencuadró |
| Las etiquetas del mapa se amontonaban sobre España | Colocó cada etiqueta a mano |
| El beso salía 3 veces | Cambió la portada |
| Había dos historias casi vacías seguidas | Convirtió una en un anillo de porcentaje |

![Capturas finales a 360 px](img/2-capturas-1.jpg)
![Capturas finales a 360 px](img/2-capturas-2.jpg)
![Capturas finales a 360 px](img/2-capturas-3.jpg)

Detalle completo en [`HANDOFF_PASS2.md`](salida/HANDOFF_PASS2.md). Comprobación final: 0 errores, 0 problemas de maquetación y 15 de 15 pruebas de funcionamiento superadas.

## 5. Lo que costó

| Pasada | Modelo | Tokens | Tiempo |
|---|---|---|---|
| 1. Contenido | Claude Opus | 174.271 | 4 min 24 s |
| 2. Diseño | Claude Fable + taste | 210.303 | 22 min 42 s |
| **Total** | | **≈ 385.000** | **≈ 27 min** |

Casi todo el tiempo de la pasada 2 son capturas de pantalla. El tamaño del chat apenas cuenta, porque lo procesa un script.

## 6. Lo que salió

```
salida/
├── wrapped/          index.html + img/  ← esto es el regalo
├── intake.json       respuestas + supuestos del agente
├── content.json      todas las historias (editable a mano y reconstruible)
├── HANDOFF_PASS1.md
└── HANDOFF_PASS2.md
```

¿Quieres cambiar un texto? Edítalo en `content.json` y vuelve a construir:

```bash
S=skills/wrapped-de-pareja/scripts
cd examples/marta-y-hugo
python3 ../../$S/photos.py scan entrada/fotos --out salida/photos.json   # una vez: indexa las fotos
python3 ../../$S/build.py salida/content.json --photos salida/photos.json --out salida/wrapped
```

*(Cada script tiene `--help` con todas sus opciones.)*

## Créditos de las fotos (Unsplash)

Adam Navarro · Alexander Mass · Bryan Dijkhuizen · Casey Horner · Cody Black · Daniel J. Schwarz · Karsten Winegeart (2) · Katharina Roehler · Lou Lou B Photo · Mesut Kaya · Nathan McBride · Timo Stern. Todas con la [licencia de Unsplash](https://unsplash.com/license). Los lugares del ejemplo son inventados: la foto de "Étretat" no es Étretat.
