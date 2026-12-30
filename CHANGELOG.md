# Changelog

Notable changes to `orbit-testing` are recorded here.

## Unreleased

- Install the built wheel and source distribution into isolated targets and import the installed
  package in CI.
- Remove workspace-root installation commands, current publication status, and stale local validation results from public guides.
- Exercise granted and denied authenticated routes through the opt-in pytest fixtures with a
  deterministic authenticator and authorizer.
- Document application test setup examples and set the async fixture loop scope explicitly for
  stable pytest behavior.
- Initial release notes for in-process ASGI client and application-level pytest fixtures, including
  lifespan handling, bounded request and response framing, and explicit HTTP scope behavior.
- Documented bounded local container helpers and clarified that this package does not establish
  network TLS, proxy behavior, provider compatibility, or production infrastructure behavior.
