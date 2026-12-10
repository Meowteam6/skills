"""Stage 3: validate an intake file and print the step order.
python -m deploy.intake.validate deploy/intake/acme.yaml"""
from __future__ import annotations

import json
import pathlib
import sys

import jsonschema
import yaml

SCHEMA = json.loads((pathlib.Path(__file__).parent / "intake.schema.json").read_text())


def topo_order(steps: dict) -> list[str]:
    order, seen, visiting = [], set(), set()

    def visit(s: str) -> None:
        if s in seen:
            return
        if s in visiting:
            raise ValueError(f"dependency cycle at {s}")
        if s not in steps:
            raise ValueError(f"unknown dependency {s}")
        visiting.add(s)
        for d in steps[s]["depends_on"]:
            visit(d)
        visiting.discard(s)
        seen.add(s)
        order.append(s)

    for s in steps:
        visit(s)
    return order


def validate(intake: dict) -> list[str]:
    jsonschema.validate(intake, SCHEMA)
    for name, step in intake["steps"].items():
        if step["kind"] == "human" and "owner" not in step:
            raise ValueError(f"human step {name} needs an owner")
    c = intake["compliance"]
    if c["contains_phi"] and any(v["agreement"] != "BAA" for v in c["approved_vendors"]):
        raise ValueError("contains_phi=true: every approved vendor needs a BAA")
    return topo_order(intake["steps"])


def main() -> None:
    intake = yaml.safe_load(pathlib.Path(sys.argv[1]).read_text())
    try:
        order = validate(intake)
    except (jsonschema.ValidationError, ValueError) as e:
        msg = e.message if isinstance(e, jsonschema.ValidationError) else str(e)
        print(f"INVALID: {msg}")
        sys.exit(1)
    print("OK " + " -> ".join(order))


if __name__ == "__main__":
    main()
