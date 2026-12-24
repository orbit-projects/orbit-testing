# Orbit Testing

`orbit-testing` provides an in-process client for testing Orbit applications through the real
ASGI protocol, without opening sockets or installing another web framework.

From the Orbit workspace root, install Core and the test client with:

```bash
python -m pip install -e ./orbit-core -e ./orbit-testing
```

```python
from orbit import Application, ApplicationConfig
from orbit.asgi import ASGIApplication, Response
from orbit_testing import TestClient

application = Application(ApplicationConfig(name="example"))


@application.router.route("/", name="home")
async def home(request):
    return Response.text("hello")


async def test_home():
    async with TestClient(ASGIApplication(application)) as client:
        response = await client.request("GET", "/")
    assert response.status == 200
    assert response.body == b"hello"
```

The client sends ASGI lifespan startup and shutdown messages, bounds request path/query/header
inputs using Core's public HTTP limits, preserves repeated response headers, and rejects malformed
response framing. It accepts origin-relative request targets only, lowercases ASGI request header
names, and decodes response header values using HTTP's Latin-1 mapping. Captured responses default to a 16 MiB body limit and 65,536 frames; applications
can lower or raise these within the hard 1 GiB and 1,000,000-frame bounds. Its requests are fully
buffered and it models a client disconnect after the request body; it is not a browser, socket
client, load generator, or substitute for host-level integration tests. Use
`TestClient(app, scheme="https")` to exercise TLS-gated handlers with an HTTPS ASGI scope; this does
not establish TLS or validate certificates, reverse proxies, or ingress configuration.

## Local development services

`orbit-testing` can start an explicitly configured Docker or Podman container for integration tests.
The engine must already be installed and running; this package does not install or configure it.

```python
from orbit_testing import ContainerService, ContainerSpec

redis = ContainerService(
    ContainerSpec(image="redis:7.4.2", container_port=6379),
    engine="docker",  # or "podman"
)
async with redis as service:
    host, port = service.endpoint.rsplit(":", 1)
    # Connect a client to host and int(port), then exercise the integration.
    ...
```

The helper binds a random host port to `127.0.0.1`, defaults to one CPU, 512 MiB of memory, and 256
processes per container, waits for TCP readiness within a configured deadline, and stops the
container when the async context exits. Resource limits can be adjusted within validated bounds.
Use immutable image tags or digests for repeatable tests. Environment values are passed through the engine process environment, never
interpolated into shell commands or command-line arguments; exceptions omit engine output. The
helper is for trusted local images and does not create cloud resources or validate provider
behavior. Access to a Docker or Podman engine can grant broad host control, so only run trusted
images and test code.

## Application-level pytest fixtures

Install the test extra and enable the opt-in plugin in the application repository's
`tests/conftest.py`:

```bash
python -m pip install -e ./orbit-core -e './orbit-testing[test]'
```

Both commands run from the Orbit workspace root. The `test` extra provides pytest and
pytest-asyncio without adding either dependency to runtime installations.

```python
import pytest
from orbit import Application, ApplicationConfig
from orbit.asgi import Response

pytest_plugins = ["orbit_testing.pytest_plugin"]


@pytest.fixture
def orbit_application():
    app = Application(ApplicationConfig(name="shop"))

    @app.router.route("/health", name="health")
    async def health(request):
        return Response.json({"status": "ok"})

    return app
```

Application tests can then use the function-scoped client fixture:

```python
async def test_health(orbit_client):
    response = await orbit_client.request("GET", "/health")
    assert response.status == 200
    assert response.json() == {"status": "ok"}
```

The plugin is opt-in and imports only in the application's test environment. Its default
`orbit_application` fixture is an empty application; override it to compose the actual routes,
plugins, and dependencies under test. The `orbit_client` fixture starts and stops that application
for each test. Use `@pytest.mark.asyncio` or configure `asyncio_mode = "auto"` for async tests.
The fixture exercises Orbit's in-process ASGI contract; it does not test network listeners,
reverse proxies, TLS transport, or production infrastructure.

For authenticated routes, override `orbit_asgi_application` to build Core's `ASGIApplication` with
the application's authenticator and authorizer. Requests made through `orbit_client` then exercise
the same route-role checks and denial responses as other ASGI tests. Keep real authorization enabled
in tests that claim to cover protected routes; inject deterministic identities and policies instead
of bypassing the security boundary.

## Status

This package is alpha; its API is not stable and it is not yet a published release. It supports
Python 3.11 through 3.14.

## Workspace development

For the Orbit multi-repository development workspace, install this package editable before running
Core or sibling integration tests:

```bash
python -m pip install -e ../orbit-testing
```

## Documentation

The package-specific guides cover [architecture](docs/architecture/overview.md), [operations and security](docs/operations/README.md), and [development](docs/development/README.md), with [security guidance](docs/security/overview.md). The [documentation index](docs/README.md) links to the full package overview and project policies.

See the [changelog](CHANGELOG.md) for release history.

## Development

```bash
python -m pip install -e '.[dev]'
pytest
ruff check .
mypy
```

Licensed under Apache-2.0.

