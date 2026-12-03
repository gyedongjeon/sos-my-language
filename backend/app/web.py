"""What the routes are written with, named in one place: FastAPI and Pydantic, or on Android,
where Pydantic cannot run, what stands in for them (`plain.py`)."""

import os

# Set by the Android app before it starts Python.
if os.environ.get("SOS_MY_LANGUAGE_PLAIN"):
    from .plain import (
        APIRouter,
        BaseModel,
        Field,
        HTTPException,
        Query,
        Response,
        StringConstraints,
        ValidationError,
        model_validator,
    )
else:
    from fastapi import APIRouter, HTTPException, Query, Response
    from pydantic import BaseModel, Field, StringConstraints, ValidationError, model_validator

__all__ = [
    "APIRouter",
    "BaseModel",
    "Field",
    "HTTPException",
    "Query",
    "Response",
    "StringConstraints",
    "ValidationError",
    "model_validator",
]
