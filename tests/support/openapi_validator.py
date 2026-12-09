from pathlib import Path

import yaml
from jsonschema import RefResolver
from openapi_schema_validator import OAS30Validator


OPENAPI_FILE = Path(__file__).resolve().parents[2] / "openapi.yaml"

with OPENAPI_FILE.open(encoding="utf-8") as file:
    OPENAPI_SPEC = yaml.safe_load(file)


def validate_openapi_schema(response_data, schema_name):
    schema = OPENAPI_SPEC["components"]["schemas"][schema_name]

    validator = OAS30Validator(
        schema,
        resolver=RefResolver.from_schema(OPENAPI_SPEC),
    )

    validator.validate(response_data)
