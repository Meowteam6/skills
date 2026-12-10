"""Stage 6: turn the customer's signed-off requirement rows (Google Sheet exported as CSV,
or read via a Sheets MCP server) into one Gherkin scenario + one pytest module per row.
python -m deploy.uat.generate deploy/uat/requirements.csv"""
import csv
import json
import pathlib
import sys

from deploy.uat.checks.library import CHECKS

OUT = pathlib.Path(__file__).parent / "generated"

TEST = '''"""{id}: {requirement}
Given {given}. When {when}. Then {then}.
Signed off by {signed_off_by}. Generated from the requirements sheet; edit the sheet, not this file."""
import pytest

from deploy.uat.checks.library import {check}

ENVS = {envs!r}
{marker}

def test_{slug}(env, customer):
    if env not in ENVS:
        pytest.skip(f"{id} does not run in {{env}}")
    {check}(customer, env, **{params!r})
'''


def generate(csv_path: str) -> list[pathlib.Path]:
    OUT.mkdir(exist_ok=True)
    written = []
    with open(csv_path, newline="") as f:
        for row in csv.DictReader(f):
            if not row["signed_off_by"].startswith("human:"):
                raise ValueError(f"{row['id']} is not signed off; the customer signs off before tests are generated")
            if row["check"] not in CHECKS:
                raise ValueError(f"{row['id']}: unknown check {row['check']}; add it to checks/library.py")
            envs = row["envs"].split("|")
            slug = row["id"].lower()
            fields = {**row, "slug": slug, "envs": envs, "params": json.loads(row["params"] or "{}")}
            body = TEST.format(**fields,
                               marker="pytestmark = pytest.mark.prod_safe\n" if "prod" in envs else "")
            path = OUT / f"test_{slug}.py"
            path.write_text(body)
            (OUT / f"{slug}.feature").write_text(
                f"Feature: {row['requirement']}\n  Scenario: {row['id']}\n    Given {row['given']}\n"
                f"    When {row['when']}\n    Then {row['then']}\n")
            written.append(path)
    return written


if __name__ == "__main__":
    for p in generate(sys.argv[1]):
        print(p)
