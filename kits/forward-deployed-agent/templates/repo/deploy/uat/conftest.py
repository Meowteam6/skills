import pytest


def pytest_addoption(parser):
    parser.addoption("--env", default="local", choices=["local", "staging", "canary", "prod"])
    parser.addoption("--customer", default="acme")


def pytest_configure(config):
    config.addinivalue_line("markers", "prod_safe: read-only check that may run against prod")


@pytest.fixture
def env(request):
    return request.config.getoption("--env")


@pytest.fixture
def customer(request):
    return request.config.getoption("--customer")
