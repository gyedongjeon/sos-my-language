"""What stands in for Pydantic on Android accepts, refuses, and writes the same as Pydantic does."""

import os
import subprocess
import sys
from pathlib import Path
from typing import Annotated, Literal

import pydantic
import pytest

from app import plain

BACKEND = Path(__file__).parent.parent


def models(of):
    """The same models, made with Pydantic or with what stands in for it."""

    class Inner(of.BaseModel):
        text: str = of.Field(min_length=1, description="A text.")
        note: str = ""

    Typed = Annotated[str, of.StringConstraints(strip_whitespace=True, min_length=1)]

    class Model(of.BaseModel):
        text: str = of.Field(min_length=2, max_length=4, pattern=r"^a\S+$", description="Starts with a.")
        number: int = of.Field(default=1, ge=0, le=5)
        flag: bool = False
        choice: Literal["", "x", "y"] = "x"
        inner: Inner | None = of.Field(default=None, description="One.")
        items: list[Inner] = of.Field(default=[], description="More.")
        words: list[str] = []
        short: Annotated[Typed, of.StringConstraints(max_length=3)] | None = None
        maybe: int | None = None
        seconds: float = 0.5

    class AtLeastOne(of.BaseModel):
        items: list[Inner] = of.Field(min_length=1)

    class Pair(of.BaseModel):
        low: int
        high: int

        @of.model_validator(mode="after")
        def in_order(self):
            if self.low > self.high:
                raise ValueError("Out of order.")
            return self

    class Wider(Inner):
        id: int

    return {"Model": Model, "AtLeastOne": AtLeastOne, "Pair": Pair, "Wider": Wider}


REAL, PLAIN = models(pydantic), models(plain)

CASES = [
    ("Model", values)
    for values in [
        {"text": "abc"},
        {},
        {"text": "a"},
        {"text": "abcde"},
        {"text": "bcd"},
        {"text": "a b"},
        {"text": 12},
        {"text": None},
        {"text": "abc", "unknown": 1},
        *({"text": "abc", "number": value} for value in (0, 5, 6, -1, "3", " 3 ", "x", "", 2.0, 2.5, True, None, [], 10**30)),
        *({"text": "abc", "flag": value} for value in (True, 0, 1, 2, "true", "off", "maybe", None, 1.0)),
        *({"text": "abc", "choice": value} for value in ("", "y", "z", None, 1)),
        *({"text": "abc", "inner": value} for value in (None, {"text": "t"}, {"text": ""}, {}, "t", [])),
        *({"text": "abc", "items": value} for value in ([], [{"text": "t"}], [{"text": ""}], {}, None, "t")),
        *({"text": "abc", "words": value} for value in (["a"], [1], "a", None)),
        *({"text": "abc", "short": value} for value in (" ab ", "  ", "abcd", " abc  ", None, 1)),
        *({"text": "abc", "seconds": value} for value in (0, 2, -1.5, "1.5", " 2 ", "1e3", "x", "", True, None, [])),
        *({"text": "abc", "maybe": value} for value in (None, 1, "1", "x")),
    ]
] + [
    ("AtLeastOne", {"items": []}),
    ("AtLeastOne", {"items": [{"text": "t"}]}),
    ("Pair", {"low": 1, "high": 2}),
    ("Pair", {"low": 2, "high": 1}),
    ("Pair", {"low": 2}),
    ("Wider", {"id": 1, "text": "t"}),
    ("Wider", {"text": "t"}),
    *(("Pair", value) for value in (None, [], "x", 1)),
]


def outcome(of, model, values):
    try:
        made = model.model_validate(values)
    except of.ValidationError:
        return "refused"
    return made.model_dump(), made.model_fields_set


@pytest.mark.parametrize("name, values", CASES)
def test_the_same_values_are_accepted_and_refused(name, values):
    assert outcome(plain, PLAIN[name], values) == outcome(pydantic, REAL[name], values)


@pytest.mark.parametrize("name", REAL)
def test_the_schema_in_the_prompts_is_the_same(name):
    assert PLAIN[name].model_json_schema() == REAL[name].model_json_schema()


def test_json_is_read_and_written_the_same():
    values = {"text": "abé", "items": [{"text": "한"}], "flag": True}
    real, plain_ = REAL["Model"](**values), PLAIN["Model"](**values)
    assert plain_.model_dump_json() == real.model_dump_json()
    assert PLAIN["Model"].model_validate_json(real.model_dump_json()) == plain_
    for text in ("", "{", "[]", "null", '{"text": 1}'):
        with pytest.raises(plain.ValidationError):
            PLAIN["Model"].model_validate_json(text)


def test_a_list_left_out_is_not_shared():
    one, other = PLAIN["Model"](text="abc"), PLAIN["Model"](text="abc")
    one.words.append("mine")
    assert other.words == []


def test_a_copy_can_have_other_values():
    one = PLAIN["Model"](text="abc")
    assert one.model_copy(update={"number": 3}).number == 3
    assert one.number == 1


def test_a_model_keeps_its_methods():
    class Named(plain.BaseModel):
        name: str

        def greeting(self):
            return f"Hello {self.name}"

    assert Named(name="you").greeting() == "Hello you"


# The schemas of the app's own models, which are part of what the AI model is asked.
SCHEMAS = """
import importlib, json, pathlib
from app.web import BaseModel
found = {}
for name in ("conversation", "corrections", "history", "llm", "other_apps", "own_language", "patterns",
             "review", "settings", "topics", "word_lookup"):
    for key, model in vars(importlib.import_module("app." + name)).items():
        if isinstance(model, type) and issubclass(model, BaseModel) and model is not BaseModel:
            found[f"{name}.{key}"] = model.model_json_schema()
print(json.dumps(found, sort_keys=True))
"""


def _run(code, **environment):
    done = subprocess.run(
        [sys.executable, "-c", code], cwd=BACKEND, capture_output=True, text=True, env={**os.environ, **environment}
    )
    assert done.returncode == 0, done.stderr
    return done.stdout


def test_the_app_asks_with_the_same_schemas():
    written = _run(SCHEMAS, SOS_MY_LANGUAGE_PLAIN="1")
    assert len(written) > 1000
    assert written == _run(SCHEMAS)
