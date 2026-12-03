"""What the routes need of FastAPI and Pydantic, in Python alone.

Pydantic's core is not built for Android, so the Android app runs the same routes with this
instead (see `web.py`). Only what they use is here; `tests/test_plain.py` holds it to Pydantic's
behavior, and every test of a request runs over it as well (`tests/test_bridge.py`).
"""

import copy
import json
import re
from functools import cache
from inspect import Parameter, signature
from types import NoneType, UnionType
from typing import Annotated, Any, Literal, Union, get_args, get_origin, get_type_hints

MISSING: Any = object()


class HTTPException(Exception):
    def __init__(self, status_code: int, detail: str = ""):
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


class Response:
    def __init__(self, status_code: int | None = None):
        self.status_code = status_code


class ValidationError(ValueError):
    """What is wrong with a value, and where."""


class Constraints:
    """What a value must keep to besides its type; also a field's default and description."""

    def __init__(
        self,
        default: Any = MISSING,
        *,
        min_length: int | None = None,
        max_length: int | None = None,
        pattern: str | None = None,
        ge: int | None = None,
        le: int | None = None,
        strip_whitespace: bool = False,
        description: str | None = None,
    ):
        self.default = default
        self.min_length, self.max_length, self.pattern = min_length, max_length, pattern
        self.ge, self.le = ge, le
        self.strip_whitespace = strip_whitespace
        self.description = description


Field = Query = StringConstraints = Constraints


def model_validator(mode: str):
    """A method that checks a model as a whole, once its fields are there."""
    assert mode == "after"

    def mark(method):
        method.checks_model = True
        return method

    return mark


_TRUE = {"1", "on", "t", "true", "y", "yes"}
_FALSE = {"0", "off", "f", "false", "n", "no"}
_INT = re.compile(r"[+-]?\d+(\.0+)?")
_FLOAT = re.compile(r"[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?")


def _string(value):
    if not isinstance(value, str):
        raise ValidationError("a text is expected")
    return value


def _integer(value):
    if isinstance(value, int):
        return int(value)
    if isinstance(value, float) and value.is_integer():
        return int(value)
    if isinstance(value, str) and _INT.fullmatch(value.strip()):
        return int(value.strip().split(".")[0])
    raise ValidationError("a whole number is expected")


def _number(value):
    if isinstance(value, (int, float)) or (isinstance(value, str) and _FLOAT.fullmatch(value.strip())):
        return float(value)
    raise ValidationError("a number is expected")


def _boolean(value):
    if isinstance(value, (bool, int, float)) and value in (0, 1):
        return bool(value)
    if isinstance(value, str) and value.lower() in _TRUE | _FALSE:
        return value.lower() in _TRUE
    raise ValidationError("true or false is expected")


_SIMPLE = {str: _string, int: _integer, float: _number, bool: _boolean}
_JSON_TYPES = {str: "string", int: "integer", float: "number", bool: "boolean"}


def _constrain(value, constraints: Constraints):
    if value is None:
        return value
    if constraints.strip_whitespace:
        value = value.strip()
    if constraints.min_length is not None and len(value) < constraints.min_length:
        raise ValidationError(f"at least {constraints.min_length} expected")
    if constraints.max_length is not None and len(value) > constraints.max_length:
        raise ValidationError(f"at most {constraints.max_length} expected")
    # "$" is the very end, as it is to Pydantic.
    if constraints.pattern is not None and not re.search(re.sub(r"\$$", r"\\Z", constraints.pattern), value):
        raise ValidationError("not of the expected form")
    if constraints.ge is not None and value < constraints.ge:
        raise ValidationError(f"less than {constraints.ge}")
    if constraints.le is not None and value > constraints.le:
        raise ValidationError(f"more than {constraints.le}")
    return value


def convert(value, kind):
    """A value as the type it is declared with; raises ValidationError when it is not one."""
    origin, args = get_origin(kind), get_args(kind)
    if origin is Annotated:
        value = convert(value, args[0])
        for constraints in args[1:]:
            value = _constrain(value, constraints)
        return value
    if origin in (Union, UnionType):
        if value is None and NoneType in args:
            return None
        (only,) = (arg for arg in args if arg is not NoneType)
        return convert(value, only)
    if origin is Literal:
        if not any(type(value) is type(arg) and value == arg for arg in args):
            raise ValidationError(f"one of {args} is expected")
        return value
    if origin is list:
        if not isinstance(value, list):
            raise ValidationError("a list is expected")
        return [convert(item, args[0]) for item in value]
    if kind in _SIMPLE:
        return _SIMPLE[kind](value)
    if isinstance(kind, type) and issubclass(kind, BaseModel):
        return kind.model_validate(value)
    raise TypeError(f"Values of type {kind} are not supported.")


@cache
def _fields(model: type["BaseModel"]) -> dict[str, tuple[Any, Constraints]]:
    """The type and the constraints of each field, those of the models it extends first."""
    hints = get_type_hints(model, include_extras=True)
    fields = {}
    for name, kind in hints.items():
        default = getattr(model, name, MISSING)
        fields[name] = (kind, default if isinstance(default, Constraints) else Constraints(default))
    return fields


def _ordered(model: type["BaseModel"]) -> list[str]:
    """The names of the fields in the order they are written, those of the base first."""
    names: dict[str, None] = {}
    for base in reversed(model.__mro__):
        if base is not BaseModel and issubclass(base, BaseModel):
            names.update(dict.fromkeys(name for name in get_type_hints(base) if name in _fields(model)))
    return list(names)


class BaseModel:
    model_fields_set: set[str]

    def __init_subclass__(cls):
        cls.model_fields_set = set()

    def __init__(self, **values):
        fields = _fields(type(self))
        chosen = set()
        for name in _ordered(type(self)):
            kind, constraints = fields[name]
            if name in values:
                try:
                    value = _constrain(convert(values[name], kind), constraints)
                except ValidationError as e:
                    raise ValidationError(f"{name}: {e}") from None
                chosen.add(name)
            elif constraints.default is MISSING:
                raise ValidationError(f"{name}: missing")
            else:
                value = copy.deepcopy(constraints.default)
            setattr(self, name, value)
        self.model_fields_set = chosen
        for base in type(self).__mro__:
            for method in vars(base).values():
                if getattr(method, "checks_model", False):
                    try:
                        method(self)
                    except ValidationError:
                        raise
                    except ValueError as e:
                        raise ValidationError(str(e)) from None

    def __eq__(self, other):
        return type(other) is type(self) and other.model_dump() == self.model_dump()

    def __repr__(self):
        return f"{type(self).__name__}({self.model_dump()})"

    @classmethod
    def model_validate(cls, value):
        if isinstance(value, cls):
            return value
        if not isinstance(value, dict):
            raise ValidationError("an object is expected")
        return cls(**{name: value[name] for name in _fields(cls) if name in value})

    @classmethod
    def model_validate_json(cls, text: str):
        try:
            value = json.loads(text)
        except ValueError as e:
            raise ValidationError(f"not JSON: {e}") from None
        return cls.model_validate(value)

    def model_copy(self, update: dict | None = None):
        copied = copy.copy(self)
        for name, value in (update or {}).items():
            setattr(copied, name, value)
        return copied

    def model_dump(self) -> dict:
        return {name: dump(getattr(self, name)) for name in _ordered(type(self))}

    def model_dump_json(self) -> str:
        return json.dumps(self.model_dump(), ensure_ascii=False, separators=(",", ":"))

    @classmethod
    def model_json_schema(cls) -> dict:
        """The JSON Schema Pydantic writes for the model."""
        definitions: dict[str, dict] = {}
        schema = _model_schema(cls, definitions)
        return {"$defs": definitions, **schema} if definitions else schema


del BaseModel.__annotations__["model_fields_set"]


def dump(value):
    """A value with its models as dicts, to be written as JSON."""
    if isinstance(value, BaseModel):
        return value.model_dump()
    if isinstance(value, list):
        return [dump(item) for item in value]
    return value


def _constraint_schema(kind, constraints: Constraints) -> dict:
    unit = "Items" if get_origin(kind) is list else "Length"
    named = {
        f"min{unit}": constraints.min_length,
        f"max{unit}": constraints.max_length,
        "pattern": constraints.pattern,
        "minimum": constraints.ge,
        "maximum": constraints.le,
    }
    return {name: value for name, value in named.items() if value is not None}


def _schema(kind, constraints: Constraints, definitions: dict) -> dict:
    origin, args = get_origin(kind), get_args(kind)
    if origin is Annotated:
        schema = _schema(args[0], Constraints(), definitions)
        for each in (*args[1:], constraints):
            schema.update(_constraint_schema(args[0], each))
        return schema
    if origin in (Union, UnionType):
        return {
            "anyOf": [
                {"type": "null"} if arg is NoneType else _schema(arg, constraints, definitions) for arg in args
            ]
        }
    if origin is Literal:
        return {"enum": list(args), "type": "string"}
    if origin is list:
        items = _schema(args[0], Constraints(), definitions)
        return {"type": "array", "items": items, **_constraint_schema(kind, constraints)}
    if kind in _JSON_TYPES:
        return {"type": _JSON_TYPES[kind], **_constraint_schema(kind, constraints)}
    if kind.__name__ not in definitions:
        definitions[kind.__name__] = {}
        definitions[kind.__name__] = _model_schema(kind, definitions)
    return {"$ref": f"#/$defs/{kind.__name__}"}


def _model_schema(model: type[BaseModel], definitions: dict) -> dict:
    properties, required = {}, []
    for name in _ordered(model):
        kind, constraints = _fields(model)[name]
        schema = _schema(kind, constraints, definitions)
        # What refers to another model, alone or as an option, goes by that model's title.
        if not any("$ref" in option for option in schema.get("anyOf", [schema])):
            schema["title"] = name.replace("_", " ").title()
        if constraints.default is MISSING:
            required.append(name)
        else:
            schema["default"] = constraints.default
        if constraints.description is not None:
            schema["description"] = constraints.description
        properties[name] = schema
    written = {"properties": properties, "title": model.__name__, "type": "object"}
    if required:
        written["required"] = required
    # Its own text only; that of the model it extends is not its description.
    if model.__doc__:
        written["description"] = re.sub(r"\n +", "\n", model.__doc__.strip())
    return written


class Route:
    """An address the app answers, and the function that does."""

    def __init__(self, method: str, path: str, answer, status_code: int):
        self.method, self.answer, self.status_code = method, answer, status_code
        self.pattern = re.compile(re.sub(r"\{(\w+)\}", r"(?P<\1>[^/]+)", path))

    def call(self, path: dict[str, str], query: dict[str, str], body: str) -> tuple[int, Any]:
        """The status and the value of the answer; raises ValidationError for a bad request."""
        response = Response()
        values: dict[str, Any] = {}
        for name, kind in get_type_hints(self.answer, include_extras=True).items():
            if name == "return":
                continue
            if name in path:
                values[name] = convert(path[name], kind)
            elif kind is Response:
                values[name] = response
            elif isinstance(kind, type) and issubclass(kind, BaseModel):
                values[name] = kind.model_validate_json(body)
            else:
                values[name] = self._from_query(name, kind, query)
        value = self.answer(**values)
        if isinstance(value, Response):
            return value.status_code or self.status_code, None
        return response.status_code or self.status_code, dump(value)

    def _from_query(self, name: str, kind, query: dict[str, str]):
        default = signature(self.answer).parameters[name].default
        constraints = MISSING if default is Parameter.empty else default
        if not isinstance(constraints, Constraints):
            constraints = Constraints(constraints)
        if name in query:
            return _constrain(convert(query[name], kind), constraints)
        if constraints.default is MISSING:
            raise ValidationError(f"{name}: missing")
        return constraints.default


class APIRouter:
    def __init__(self, prefix: str = ""):
        self.prefix = prefix
        self.routes: list[Route] = []

    def _add(self, method: str, path: str, status_code: int):
        def keep(answer):
            self.routes.append(Route(method, self.prefix + path, answer, status_code))
            return answer

        return keep

    def get(self, path: str, response_model=None, status_code: int = 200):
        return self._add("GET", path, status_code)

    def post(self, path: str, response_model=None, status_code: int = 200):
        return self._add("POST", path, status_code)

    def put(self, path: str, response_model=None, status_code: int = 200):
        return self._add("PUT", path, status_code)

    def delete(self, path: str, response_model=None, status_code: int = 200):
        return self._add("DELETE", path, status_code)
