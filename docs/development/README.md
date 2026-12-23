# Orbit Testing: development

This package declares support for `>=3.11,<3.15` in `pyproject.toml`. That declaration is distinct from evidence that hosted CI ran.

Use the checks for each language manifest present in this repository:

### Python package

```bash
python -m pip install -e '.[dev]' build
pytest
ruff check src tests
ruff format --check src tests
mypy
python -m pip install --upgrade 'setuptools>=84.1.0'
python -m pip_audit --skip-editable --progress-spinner off
```

Application repositories should install the optional `test` extra and enable
`orbit_testing.pytest_plugin` in their own `tests/conftest.py`. Override the function-scoped
`orbit_application` fixture to construct the application's real composition root. The plugin owns
only test lifecycle and request helpers; routes, configuration, plugin wiring, and business
assertions remain in the application repository. See the [application-level example](../../README.md#application-level-pytest-fixtures).

Optional SDKs and live-service tests are described by the package README. Do not run an opt-in live test against a shared or production service unless its own documentation explicitly supports that use.

Container-backed integration tests use `ContainerService` and require a local Docker or Podman
engine. Keep these tests opt-in when the engine is not part of the standard CI runner. Pin images,
publish ports on loopback, use synthetic credentials, and always use the async context manager so
the service is stopped after a failure. Fake the subprocess and socket boundaries for deterministic
unit coverage; a fake does not count as live-service validation.

To exercise TLS-gated application behavior, construct `TestClient(app, scheme="https")`. This sets
the ASGI scope scheme and default server port for the in-process request; it does not establish a TLS
connection, validate certificates, or test proxy and ingress configuration. Keep the default
`http` scheme for tests that should verify secure handlers reject non-TLS requests.

## Application CI example

In an application repository, include `orbit-testing[test]` in the development dependencies and
run the normal test suite with deterministic provider fakes and the in-process application client.
Adapt the Python matrix to the versions declared by that application:

```yaml
name: Tests
on:
  pull_request:
  push:
    branches: [main]
permissions:
  contents: read
jobs:
  tests:
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false
      matrix:
        python-version: ['3.11', '3.12', '3.13', '3.14']
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - uses: actions/setup-python@5fda3b95a4ea91299a34e894583c3862153e4b97 # v7.0.0
        with:
          python-version: ${{ matrix.python-version }}
      - run: python -m pip install -e '.[dev]'
      - run: python -m pytest -q -m 'not live'
```

Register the `live` marker in the application's pytest configuration. Keep tests that need live
services in a separate job that runs only on deliberate manual dispatch. Do not add provider
credentials or shared infrastructure to the default pull request job. Use disposable test resources
only when an operator deliberately starts the live job; the normal application suite should use
fakes and in-process clients.

The HTTPS-scheme option and request-target contract passed the package suite on CPython
**3.11.14, 3.12.14, 3.13.15, and 3.14.7**: 43 tests per interpreter, Ruff lint/format, strict mypy,
and wheel/sdist builds. These checks exercise the declared Python support range; they do not validate
real TLS transport, certificates, proxy headers, or ingress configuration.

## Contribution expectations

Add focused regression coverage for behavior changes. Update the README and relevant guide when a contract, configuration option, security property, lifecycle rule, or operational assumption changes. Report the exact versions and services exercised; local checks do not imply hosted CI or release validation.
