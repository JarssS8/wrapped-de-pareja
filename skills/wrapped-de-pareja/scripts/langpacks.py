"""Language packs shared by every script of the skill.

Add a language by copying the "en" block, translating it and adding the code
to PACKS. Every key is optional except `stop`; missing keys fall back to "en".
Regexes are matched case-insensitively against lower-cased message text.
"""
import re

ES = {
    "name": "Español",
    # WhatsApp media / system markers (the text a message ends with)
    "media": {
        "image": ["imagen omitida", "foto omitida"],
        "sticker": ["sticker omitido"],
        "audio": ["audio omitido", "nota de voz omitida"],
        "video": ["video omitido", "vídeo omitido"],
        "gif": ["gif omitido"],
        "document": ["documento omitido"],
        "contact": ["tarjeta de contacto omitida", "contacto omitido"],
        "media": ["<multimedia omitido>", "<archivo omitido>", "multimedia omitido"],
        "view_once": ["ver una vez", "visualización única"],
    },
    "deleted": ["se eliminó este mensaje", "eliminaste este mensaje", "este mensaje fue eliminado", "mensaje eliminado"],
    "edited": ["<se editó este mensaje.>", "<se editó este mensaje>", "se editó este mensaje"],
    "call": [r"^llamada(?! perdida)", r"^llamada de voz(?! perdida)"],
    "video_call": [r"^videollamada(?! perdida)"],
    "missed_call": [r"^llamada perdida", r"^llamada de voz perdida", r"^videollamada perdida", r"sin respuesta"],
    "location": [r"^ubicación:", r"^ubicación en tiempo real", r"^ubicación compartida"],
    "poll": [r"^encuesta:"],
    "system": ["cifrados de extremo a extremo", "cambió su código de seguridad", "cambió su número", "creó el grupo",
               "añadió a", "te añadió", "salió del grupo", "cambió el asunto", "mensajes temporales", "bloqueaste a",
               "desbloqueaste a", "es un contacto", "tu código de seguridad"],
    "attached": ["(archivo adjunto)"],
    # love / affection dictionary: canonical key -> (label, regex)
    "phrases": {
        "love_strong": ("«te amo»", r"\bte amo\b|\bte am[oó]o+\b"),
        "love": ("«te quiero»", r"\bte (?:quiero|kiero)\b(?!\s+(?:decir|preguntar|contar|comentar|pedir|enseñar|ensenar|mandar|pasar|proponer|consultar|recordar|avisar|explicar|hacer\s+una|enviar|presentar|invitar))"),
        "pet": ("«amor»", r"\bamor(?:es|cito)?\b"),
        "my_life": ("«mi vida»", r"\bmi vida\b"),
        "darling": ("«cariño»", r"\bcariñ[oa]\b"),
        "cute": ("«guapa» / «guapo»", r"\bguap[ao]s?\b|\bguapísim[ao]\b"),
        "miss_you": ("«te echo de menos»", r"\bte (?:echo de menos|extraño|hecho de menos)\b"),
        "good_morning": ("«buenos días»", r"\bbuen[oa]s? d[ií]as?\b"),
        "good_night": ("«buenas noches»", r"\bbuenas noches\b"),
        "sorry": ("«perdón» / «lo siento»", r"\bperd[oó]n(?:a|ame|ame)?\b|\blo siento\b"),
        "thanks": ("«gracias»", r"\bgracias\b"),
        "kisses": ("«besos»", r"\bbes(?:o|os|ito|itos|azo|azos)\b"),
        "hungry": ("«hambre»", r"\bhambre\b"),
    },
    # laugh styles: label -> regex on a single token (lower-case)
    "laughs": {
        "jaja": r"(?:j+a+)+j*|a+j+a+(?:j+a+)*",
        "jeje": r"(?:j+e+)+j*",
        "jiji": r"(?:j+i+)+j*",
        "haha": r"(?:h+a+)+h*|a+h+a+(?:h+a+)*",
        "jsjs": r"(?:js)+j?s*|(?:sj)+",
        "xd": r"x+d+",
        "lol": r"lo+l|lmao+|xdd+",
    },
    "months": ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"],
    "months_short": ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"],
    "month_aliases": {"setiembre": 9, "sept": 9},
    "weekdays_short": ["L", "M", "X", "J", "V", "S", "D"],
    "weekdays": ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"],
    "stop": set("""a al algo algunas algunos ante antes aquí aqui así asi aun aunque bien bueno cada casi como con contra cual cuales cuando de del desde donde dos e el él ella ellas ellos en entre era eran eres es esa esas ese eso esos esta está estaba estamos están estar estas este esto estos estoy estás fue fueron fui ha había han has hasta hay he hemos hace hacer hago hoy igual la las le les lo los luego mas más me mi mí mis mucho muchos muy nada ni no nos nosotros o os otra otras otro otros para pero poco por porque pues que qué quien quién se sea ser si sí sin sobre solo sólo son soy su sus también tambien tanto te ti tiene tienes tengo todo todos tu tú tus un una uno unos va vale vamos van vas voy y ya yo ok okay vale eh ah ay oye pa pq porq xq q k d x tb tmb tbn ahora entonces luego mismo dice dijo creo ver vez ese esa algo ademas además ser estoy estás está sea sean eso cosa cosas ir voy vas va bien mal muy tan mejor peor así esto aquí allí ahí alli ahi omitido omitida imagen sticker audio video vídeo mensaje editó editado eliminó gif documento https http www com""".split()),
    "ui": {
        "start": "Empezar", "next": "Siguiente", "prev": "Anterior", "continue": "Seguir", "again": "Ver otra vez",
        "hint": "Toca a la derecha para avanzar, a la izquierda para volver. Mantén pulsado para pausar.",
        "story_of": "Historia {i} de {n}", "correct": "¡Correcto!", "wrong": "Pues no.", "result": "Resultado",
        "quiz_full": "Pleno. Os sabéis el chat de memoria.", "quiz_good": "Casi pleno. Nada mal.",
        "quiz_bad": "Toca releer el chat. Entero.", "sound_on": "Activar música", "sound_off": "Silenciar música",
        "song_hint": "dale play y vuelve aquí", "soundtrack": "Banda sonora", "days": "días", "day": "día",
        "decimal": ",", "thousands": ".",
    },
}

EN = {
    "name": "English",
    "media": {
        "image": ["image omitted", "photo omitted"],
        "sticker": ["sticker omitted"],
        "audio": ["audio omitted", "voice note omitted"],
        "video": ["video omitted"],
        "gif": ["gif omitted"],
        "document": ["document omitted"],
        "contact": ["contact card omitted"],
        "media": ["<media omitted>", "media omitted"],
        "view_once": ["view once"],
    },
    "deleted": ["this message was deleted", "you deleted this message", "message deleted"],
    "edited": ["<this message was edited>", "this message was edited"],
    "call": [r"^voice call(?! missed)"],
    "video_call": [r"^video call"],
    "missed_call": [r"^missed voice call", r"^missed video call", r"no answer"],
    "location": [r"^location:", r"^live location"],
    "poll": [r"^poll:"],
    "system": ["end-to-end encrypted", "security code changed", "changed their phone number", "created group",
               "changed the subject", "disappearing messages", "you blocked", "you unblocked", "is a contact"],
    "attached": ["(file attached)"],
    "phrases": {
        "love_strong": ("“I love you”", r"\b(?:i\s+)?love\s+(?:you|u|ya)\b(?!r)|\bily\b|\bi\s+luv\s+(?:you|u)\b"),
        "love": ("“love you”", r"\blove\s+(?:you|u|ya)\b(?!r)"),
        "pet": ("“babe”", r"\bbabe\b|\bbaby\b|\bbae\b"),
        "my_life": ("“my love”", r"\bmy love\b"),
        "darling": ("“honey”", r"\bhoney\b|\bdarling\b|\bsweetheart\b"),
        "cute": ("“beautiful” / “handsome”", r"\bbeautiful\b|\bhandsome\b|\bgorgeous\b|\bcutie\b"),
        "miss_you": ("“I miss you”", r"\bmiss\s+(?:you|u|ya)\b"),
        "good_morning": ("“good morning”", r"\bgood\s?morning\b|\bmorning\b"),
        "good_night": ("“good night”", r"\bgood\s?night\b|\bnight night\b|\bnighty\b"),
        "sorry": ("“sorry”", r"\bsorry\b|\bmy bad\b"),
        "thanks": ("“thank you”", r"\bthank(?:s| you)\b|\bthx\b|\bty\b"),
        "kisses": ("“kisses”", r"\bkiss(?:es)?\b|\bxoxo\b|\bxx+\b"),
        "hungry": ("“hungry”", r"\bhungry\b|\bstarving\b"),
    },
    "laughs": {
        "haha": r"(?:h+a+)+h*|a+h+a+(?:h+a+)*",
        "hehe": r"(?:h+e+)+h*",
        "lol": r"lo+l+|lmao+|lmfao+|rofl",
        "xd": r"x+d+",
    },
    "months": ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"],
    "months_short": ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"],
    "month_aliases": {"sept": 9},
    "weekdays_short": ["M", "T", "W", "T", "F", "S", "S"],
    "weekdays": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
    "stop": set("""a about above after again all am an and any are as at be because been before being below between both but by can could did do does doing down during each few for from further had has have having he her here hers herself him himself his how i if in into is it its itself just me more most my myself no nor not now of off on once only or other our ours out over own same she should so some such than that the their theirs them then there these they this those through to too under until up very was we were what when where which while who whom why will with would you your yours yourself im i'm dont don't it's its gonna wanna yeah yes ok okay oh u ur r ya lol like get got go going one know think see well also still really just can't cant wont won't omitted image sticker audio video message deleted edited gif document https http www com""".split()),
    "ui": {
        "start": "Start", "next": "Next", "prev": "Previous", "continue": "Continue", "again": "Watch again",
        "hint": "Tap right to go on, left to go back. Press and hold to pause.",
        "story_of": "Story {i} of {n}", "correct": "Correct!", "wrong": "Nope.", "result": "Score",
        "quiz_full": "Perfect score. You know the chat by heart.", "quiz_good": "Almost perfect. Not bad at all.",
        "quiz_bad": "Time to reread the chat. All of it.", "sound_on": "Play music", "sound_off": "Mute music",
        "song_hint": "hit play and come back", "soundtrack": "Soundtrack", "days": "days", "day": "day",
        "decimal": ".", "thousands": ",",
    },
}

PACKS = {"es": ES, "en": EN}


def pack(code):
    p = dict(EN)
    p.update(PACKS.get(code, EN))
    return p


def all_media_markers():
    """(kind, marker) for every language, longest first so captions are split correctly."""
    out = []
    for code, p in PACKS.items():
        for kind, ms in p["media"].items():
            for m in ms:
                out.append((kind, m))
    return sorted(out, key=lambda x: -len(x[1]))


def detect_language(texts, sample=4000):
    """Very small stop-word vote. Returns the best language code."""
    score = {c: 0 for c in PACKS}
    tok = re.compile(r"[a-záéíóúñüçàèìòùâêîôûäëïöß']+")
    for t in texts[:sample]:
        for w in tok.findall(t.lower()):
            for c, p in PACKS.items():
                if w in p["stop"]:
                    score[c] += 1
    return max(score, key=score.get) if any(score.values()) else "en"


def month_from_word(word):
    """Return month number for a month name/abbreviation in any pack, else None."""
    w = word.lower().strip(".,-_")
    for p in PACKS.values():
        if w in p["months"]:
            return p["months"].index(w) + 1
        if w in p["months_short"] and len(w) >= 3:
            return p["months_short"].index(w) + 1
        if w in p.get("month_aliases", {}):
            return p["month_aliases"][w]
    return None
