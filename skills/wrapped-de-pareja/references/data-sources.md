# How to get each input (give the user these exact steps)

Ask for ONE input per message and paste only the steps for the user's phone (ask "¿iPhone
o Android?" first if you do not know). Wait for the file before asking for the next one.

## WhatsApp chat export (required)

**iPhone:** open the chat -> tap the contact's name at the top -> scroll down ->
**Exportar chat** -> **Sin archivos** -> save to Files / AirDrop / mail it to yourself.
You get a `.zip` with `_chat.txt` inside (unzip it).
**Android:** open the chat -> ⋮ (top right) -> **Más** -> **Exportar chat** -> **Sin archivos**
-> save to Drive / send by mail. You get `Chat de WhatsApp con X.txt`.

English menus: *Contact name -> Export Chat -> Without Media* (iPhone); *⋮ -> More -> Export
chat -> Without media* (Android).

It must be the 1-to-1 chat of the couple, not a group. Notes: "Sin archivos" keeps it small and private; media appear as placeholders that we
count ("imagen omitida", "<Multimedia omitido>"). Very long chats may be truncated by
WhatsApp (gaps are reported by the analyser). Android exports do not list calls.

## Photos (required for the photo stories)

Make one folder (e.g. `Wrapped`) with one sub-folder per moment, named **`<lugar> <mes>`**:
`nieve enero`, `cumple marzo`, `lisboa abril`, `playa julio` (English month names and
`2026-08 fiestas` also work). 2-8 photos per folder, 20-60 in total.
- Prefer **originals** from the gallery (iPhone: Fotos -> select -> Compartir -> Guardar en
  Archivos, or AirDrop to a Mac; Android/Google Photos: Descargar). Photos re-sent through
  WhatsApp lose quality and date/location.
- HEIC is fine (converted automatically if `pillow-heif` is installed).
- Include at least one photo of both of you per folder and one great photo for the end.

## Tricount

App -> open the tricount -> ⚙️ / "..." -> **Exportar** (CSV or Excel) -> send. Columns like
Title/Amount/Date/Paid by/Category are auto-detected.

## Revolut (personal or joint account)

App -> Accounts -> the account -> **Extracto / Statement** -> **Excel (CSV)** -> period
-> generate. Only completed card payments count; top-ups, transfers, exchanges and refunds
are skipped.

## Splitwise

Website -> group -> "Exportar como hoja de cálculo / Export as spreadsheet" (CSV).
Payments between the two are skipped.

## Bank statement (joint account)

Online banking -> movimientos -> download CSV/Excel for the year. Auto-detection handles
`;` separators, decimal commas, "Debe/Haber" columns. If expenses are written as positive
numbers use `--sign positive`. Card numbers and IBANs are stripped from labels; transfers,
Bizum and top-ups are skipped. Files in several currencies: only the main one is summed.

## Google Maps Timeline (optional, for coordinates)

Timeline now lives on the phone: Google Maps -> profile -> **Tu cronología** -> ⋮ ->
**Exportar datos de Cronología** (Android: Ajustes -> Contenido personal). The JSON has
visits with lat/lng; you only need one coordinate per trip, so asking "¿qué ciudades?"
and looking coordinates up yourself is usually enough.

## Manual facts

Anything the user types ("12 domingos de churros, gasto medio 6,40 €", "peli el 64 % de los
viernes", "llegamos tarde al concierto de X") becomes a `fact`, `ring`,
`receipt`, `ticket`, `tv` or `text` story, shown exactly as given.
