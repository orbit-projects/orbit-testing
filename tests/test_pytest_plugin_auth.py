"""Authentication remains active in composed application tests."""


def test_plugin_exercises_authenticated_and_denied_routes(pytester) -> None:
    """The public fixtures preserve the application's configured route authorization."""
    pytester.makeconftest(
        'pytest_plugins = ["orbit_testing.pytest_plugin"]\n'
        "import pytest\n"
        "from orbit import Application, ApplicationConfig\n"
        "from orbit.asgi import ASGIApplication, Request, Response\n"
        "from orbit.errors import ErrorCategory, OrbitProblem, SecurityError\n"
        "from orbit.security import Identity, Principal\n"
        "class StaticAuthenticator:\n"
        "    async def authenticate(self, request: Request) -> Principal:\n"
        "        principal = Principal(identity=Identity(subject='operator', provider='test'),\n"
        "                            roles={'read'})\n"
        "        return principal\n"
        "class RoleAuthorizer:\n"
        "    async def authorize_roles(self, principal, required_roles) -> None:\n"
        "        if principal is None or not required_roles.issubset(principal.roles):\n"
        "            raise SecurityError(OrbitProblem(code='security.forbidden', "
        "message='Access denied.', category=ErrorCategory.SECURITY))\n"
        "@pytest.fixture\n"
        "def orbit_application():\n"
        "    app = Application(ApplicationConfig(name='secured-shop'))\n"
        "    @app.router.route('/read', name='read', roles=frozenset({'read'}))\n"
        "    async def read(request: Request) -> Response:\n"
        "        return Response.text('readable')\n"
        "    @app.router.route('/write', name='write', roles=frozenset({'write'}))\n"
        "    async def write(request: Request) -> Response:\n"
        "        return Response.text('writable')\n"
        "    return app\n"
        "@pytest.fixture\n"
        "def orbit_asgi_application(orbit_application):\n"
        "    return ASGIApplication(orbit_application, authenticator=StaticAuthenticator(), "
        "authorizer=RoleAuthorizer())\n"
    )
    pytester.makepyfile(
        "async def test_granted_role_reaches_the_route(orbit_client):\n"
        "    response = await orbit_client.request('GET', '/read')\n"
        "    assert response.status == 200\n"
        "    assert response.body == b'readable'\n"
        "async def test_missing_role_is_denied_before_the_route(orbit_client):\n"
        "    response = await orbit_client.request('GET', '/write')\n"
        "    assert response.status == 403\n"
        "    assert response.json()['code'] == 'security.forbidden'\n"
    )
    pytester.makeini(
        "[pytest]\nasyncio_mode = auto\nasyncio_default_fixture_loop_scope = function\n"
    )

    result = pytester.runpytest("-q")

    result.assert_outcomes(passed=2)
