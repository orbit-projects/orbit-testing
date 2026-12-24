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

## Release readiness

Orbit Testing is an unpublished `0.1.0` alpha package. CI builds wheel and source distributions,
installs each into a separate temporary target without resolving dependencies, and verifies the
package imports from that target. This validates archive installation and package import; it does
not validate a consumer environment with a separately released Core version or publish the
artifacts. A successful in-process test suite does not prove real server transport, TLS, proxy, or
container-engine behavior.

Before a release:

- Align the version and dated changelog entry. Review Python 3.11–3.14 support, Core dependency
  bounds, the separate `test` extra, Apache-2.0 metadata, and the contents of both distributions.
- Require the hosted Python 3.11–3.14 matrix on the release commit, including lifecycle and
  protocol tests, lint/format, strict typing, dependency audit, and artifact builds.
- Install the wheel and source distribution in clean environments with a compatible released Core
  version. Inspect the public client, pytest plugin, typing marker, package metadata, and optional
  dependencies; verify ordinary installation does not enable pytest integration or a container
  engine dependency.
- Review request/response framing, capture ceilings, lifespan timeouts and cleanup, and the
  single-use client contract. Confirm the docs distinguish the simulated HTTPS ASGI scheme from a
  TLS connection and in-process requests from network-server behavior.
- Keep container-backed checks opt-in. When intentionally validating `ContainerService`, use a
  disposable local engine and trusted images, synthetic data, loopback ports, bounded resources,
  and cleanup evidence. Do not use production credentials or datasets.
- Protect any future publishing workflow, verify package ownership and permissions, and use
  provenance and short-lived credentials where supported.

Until artifact installation and publishing controls are verified, do not publish from a local
checkout or describe this alpha as a production transport or TLS test harness.

The HTTPS-scheme option and request-target contract passed the package suite on CPython
**3.11.14, 3.12.14, 3.13.15, and 3.14.7**: 43 tests per interpreter, Ruff lint/format, strict mypy,
and wheel/sdist builds. These checks exercise the declared Python support range; they do not validate
real TLS transport, certificates, proxy headers, or ingress configuration.

## Contribution expectations

Add focused regression coverage for behavior changes. Update the README and relevant guide when a contract, configuration option, security property, lifecycle rule, or operational assumption changes. Report the exact versions and services exercised; local checks do not imply hosted CI or release validation.
