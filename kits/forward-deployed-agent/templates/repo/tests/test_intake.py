import copy
import pathlib

import jsonschema
import pytest
import yaml

from deploy.intake.validate import validate

GOOD = yaml.safe_load(pathlib.Path("deploy/intake/acme.example.yaml").read_text())


def test_example_is_valid_and_ordered():
    order = validate(GOOD)
    assert order.index("create_tenant") < order.index("configure_sso") < order.index("uat_local")


def test_saml_needs_metadata_url():
    bad = copy.deepcopy(GOOD); del bad["sso"]["idp_metadata_url"]
    with pytest.raises(jsonschema.ValidationError):
        validate(bad)


def test_secrets_must_be_references():
    bad = copy.deepcopy(GOOD); bad["data_sources"][0]["credentials_ref"] = "hunter2"
    with pytest.raises(jsonschema.ValidationError):
        validate(bad)


def test_phi_requires_baa_vendors():
    bad = copy.deepcopy(GOOD); bad["compliance"]["approved_vendors"].append({"name": "x", "agreement": "none"})
    with pytest.raises(ValueError):
        validate(bad)


def test_cycle_detected():
    bad = copy.deepcopy(GOOD); bad["steps"]["create_tenant"]["depends_on"] = ["uat_local"]
    with pytest.raises(ValueError):
        validate(bad)
