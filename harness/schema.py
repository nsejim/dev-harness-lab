"""Minimal validator for the subset of JSON Schema / OpenAPI 3.0 used in the lab.

Supports: $ref (local), type, nullable, required, properties, items, enum.
Stdlib only, so it runs in the image, on CI and in a web session alike.
"""

TYPES = {
    "object": dict,
    "array": list,
    "string": str,
    "boolean": bool,
}


def _resolve(schema, root):
    while "$ref" in schema:
        node = root
        for part in schema["$ref"].lstrip("#/").split("/"):
            node = node[part]
        schema = node
    return schema


def _type_ok(value, t):
    if t == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if t == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    return isinstance(value, TYPES[t])


def validate(value, schema, root=None, path="$"):
    """Return a list of problems; empty means valid."""
    root = root if root is not None else schema
    schema = _resolve(schema, root)
    if value is None:
        return [] if schema.get("nullable") else [f"{path} is null"]
    problems = []
    t = schema.get("type")
    if t and not _type_ok(value, t):
        return [f"{path} not {t}"]
    if "enum" in schema and value not in schema["enum"]:
        problems.append(f"{path} not in {schema['enum']}")
    if t == "object" or "properties" in schema:
        for key in schema.get("required", []):
            if key not in value:
                problems.append(f"{path}.{key} missing")
        for key, sub in schema.get("properties", {}).items():
            if key in value:
                problems += validate(value[key], sub, root, f"{path}.{key}")
    if t == "array" and "items" in schema:
        for i, item in enumerate(value):
            problems += validate(item, schema["items"], root, f"{path}[{i}]")
    return problems
