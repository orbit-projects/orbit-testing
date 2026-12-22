# ADR 0001: Opt-in application pytest fixtures

- **Status:** Accepted
- **Date:** 2026-12-23

## Context

`orbit-testing` already provides a single-use ASGI client and local integration-service helpers.
Application authors still need to repeat the same lifecycle setup in each test, while project unit
and provider contract tests have different ownership from tests of a composed application.

## Decision

Provide an opt-in pytest plugin with function-scoped fixtures for an Orbit `Application`, its
`ASGIApplication` adapter, and a lifespan-managed `TestClient`. Applications override the default
application fixture to construct their actual routes, plugins, configuration, and dependencies.
The plugin is loaded explicitly from application `conftest.py` and its dependencies live in the
optional `test` extra.

## Consequences

Application tests share startup, request, and shutdown behavior without adding pytest dependencies
to runtime installs or Core. Application code owns its composition and business assertions. The
fixtures exercise Orbit's in-process ASGI contract and do not test sockets, TLS transport, ingress,
provider behavior, or deployment. Repository unit and adapter contract suites remain separate.
