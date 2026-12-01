"""Spanish, as the app teaches it."""

import unicodedata

from ..base import Language, piper
from .openers import OPENERS
from .patterns import PATTERNS

# Small numbers as words, with their figures. "Un" and "una" are left out: they are articles far
# more often than numbers, and the gender of an article is worth hearing.
NUMBERS = dict(
    zip(
        "cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis "
        "diecisiete dieciocho diecinueve veinte treinta cuarenta cincuenta sesenta setenta ochenta noventa".split(),
        [*map(str, range(21)), "30", "40", "50", "60", "70", "80", "90"],
        strict=True,
    )
)

# Words whose written accent only tells them apart from a word that sounds the same ("tú" and
# "tu", "sí" and "si"), which speech recognition often gets wrong. Every other accent marks a
# stress that is heard and can change the meaning ("hablo" and "habló"), so it is kept.
SAME_SOUND = {
    accented: accented.translate(str.maketrans("áéíóú", "aeiou"))
    for accented in (
        "tú él mí sí sé té dé más aún sólo qué quién quiénes cuál cuáles cómo dónde adónde cuándo cuánto "
        "cuánta cuántos cuántas éste ésta éstos éstas ése ésa ésos ésas aquél aquélla aquéllos aquéllas"
    ).split()
}


def spell_out(word: str) -> str:
    """A word as it is heard: "tú" as "tu", whether its accent is one letter or two (NFD)."""
    word = unicodedata.normalize("NFC", word)
    return SAME_SOUND.get(word, word)


SPANISH = Language(
    code="es",
    name="Spanish",
    native="Español",
    locale="es-ES",
    whisper_model="small",
    subtitles=("es", "es-ES", "es-419", "es-MX", "es-US"),
    abbreviations=frozenset(
        {
            "sr.", "sra.", "srta.", "dr.", "dra.", "ud.", "uds.", "vd.", "vds.", "etc.", "p.ej.", "p.", "ej.",
            "pág.", "núm.", "aprox.", "av.", "avda.", "dto.", "tel.", "admón.", "lic.", "ing.", "prof.", "profa.",
            "ee.uu.",
        }
    ),
    spell_out=spell_out,
    numbers=NUMBERS,
    # Kokoro has Spanish voices, but they read it less well than Piper's. These are Piper's
    # Spanish voices with one speaker, the two in high quality first. Another Piper voice can still
    # be set with TTS_VOICE.
    voices=(
        piper("es_MX-claude-high", "Claude · from Mexico · female · best quality", 63_122_309 + 4_963),
        piper("es_AR-daniela-high", "Daniela · from Argentina · female · best quality", 114_199_011 + 7_248),
        piper("es_ES-davefx-medium", "Davefx · from Spain · male", 63_201_294 + 4_817),
        piper("es_MX-ald-medium", "Ald · from Mexico · male", 63_201_294 + 4_889),
        piper("es_ES-carlfm-x_low", "Carlfm · from Spain · male · lower quality", 28_130_791 + 4_159),
    ),
    sample="¡Hola! Qué alegría verte. ¿Qué tal tu semana?",
    openers=OPENERS,
    patterns=PATTERNS,
    pattern_slots='"+ infinitive", "+ subjunctive", "+ past participle", "+ gerund", "+ noun", or "…"',
    pattern_example=(
        'from "Debería haber salido antes" with "Debería haber salido" marked: "Debería haber + past participle"'
    ),
    instruction_example="Di que te arrepientes de no haber salido antes.",
    address=(
        'Use "tú" or "usted" as the situation calls for (friends, family, and classmates say "tú"; staff, '
        'officials, and strangers say "usted"), and keep to it. Until the learner shows whether they are a man '
        'or a woman, word what you say about them so that it needs neither ("¿Qué tal estás?", not '
        '"¿Estás cansado?").'
    ),
    opener_address=(
        'Use "tú" or "usted" as the situation calls for, and word it so that it needs neither a masculine nor '
        "a feminine form for the learner."
    ),
    text_address='Say "tú" to the learner, in words that need neither a masculine nor a feminine form for them.',
)
