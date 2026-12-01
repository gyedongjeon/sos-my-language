"""Russian, as the app teaches it."""

from ..base import Language, piper
from .openers import OPENERS
from .patterns import PATTERNS

# Small numbers as words, with their figures. "Одна", "одно", and "две" are the forms of
# "один" and "два" before a feminine or neuter noun.
NUMBERS = dict(
    zip(
        "ноль один два три четыре пять шесть семь восемь девять десять одиннадцать двенадцать тринадцать "
        "четырнадцать пятнадцать шестнадцать семнадцать восемнадцать девятнадцать двадцать тридцать сорок "
        "пятьдесят шестьдесят семьдесят восемьдесят девяносто".split(),
        [*map(str, range(21)), "30", "40", "50", "60", "70", "80", "90"],
        strict=True,
    )
)
NUMBERS |= {"одна": "1", "одно": "1", "две": "2"}


def spell_out(word: str) -> str:
    """ "ё" as "е": most Russian print, and speech recognition, leave out its dots."""
    return word.replace("ё", "е")


RUSSIAN = Language(
    code="ru",
    name="Russian",
    native="Русский",
    locale="ru-RU",
    whisper_model="small",
    subtitles=("ru", "ru-RU"),
    abbreviations=frozenset(
        {
            "т.е.", "т.д.", "т.п.", "т.к.", "т.н.", "г.", "гг.", "ул.", "пр.", "д.", "кв.", "им.", "др.", "см.",
            "стр.", "напр.", "руб.", "коп.", "тыс.", "млн.", "млрд.", "проф.", "доц.", "акад.",
        }
    ),
    spell_out=spell_out,
    numbers=NUMBERS,
    # Kokoro has no Russian voice. These are Piper's Russian voices, all with one speaker and in
    # medium quality. Another Piper voice can still be set with TTS_VOICE.
    voices=(
        piper("ru_RU-irina-medium", "Irina · female", 63_201_294 + 4_765),
        piper("ru_RU-denis-medium", "Denis · male", 63_201_294 + 4_823),
        piper("ru_RU-dmitri-medium", "Dmitri · male", 63_201_294 + 4_824),
        piper("ru_RU-ruslan-medium", "Ruslan · male", 63_201_294 + 4_882),
    ),
    sample="Привет! Как здорово тебя видеть. Как прошла твоя неделя?",
    openers=OPENERS,
    patterns=PATTERNS,
    pattern_slots='"+ infinitive", "+ genitive", "+ dative", "+ past", "perfective", or "…"',
    pattern_example='from "Надо было выйти раньше" with "Надо было выйти" marked: "Надо было + infinitive"',
    instruction_example="Скажи, что теперь жалеешь: надо было выйти раньше.",
    address=(
        'Use "ты" or "вы" as the situation calls for (friends, family, and classmates say "ты"; staff, '
        'officials, and strangers say "вы"), and keep to it. Until the learner shows whether they are a man '
        'or a woman, word what you say about them so that it needs neither ("ты здесь", not "ты пришёл").'
    ),
    opener_address=(
        'Use "ты" or "вы" as the situation calls for, and word it so that it needs neither a masculine nor '
        "a feminine form for the learner."
    ),
    text_address='Say "ты" to the learner, in words that need neither a masculine nor a feminine form for them.',
)
