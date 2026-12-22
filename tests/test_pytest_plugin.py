"""Application-level pytest fixture integration tests."""


def test_plugin_runs_a_composed_application_through_its_lifespan(pytester) -> None:
    """The public fixture can test app routes and owns startup and shutdown."""
    pytester.makeconftest(
        'pytest_plugins = ["orbit_testing.pytest_plugin"]\n'
        "import pytest\n"
        "from orbit import Application, ApplicationConfig\n"
        "from orbit.asgi import Response\n"
        "@pytest.fixture\n"
        "def orbit_application():\n"
        '    app = Application(ApplicationConfig(name="shop"))\n'
        '    @app.router.route("/health", name="health")\n'
        "    async def health(request):\n"
        '        return Response.json({"status": "ok"})\n'
        "    return app\n"
    )
    pytester.makepyfile(
        "import pytest\n"
        "@pytest.mark.asyncio\n"
        "async def test_health(orbit_client):\n"
        '    response = await orbit_client.request("GET", "/health")\n'
        "    assert response.status == 200\n"
        '    assert response.json() == {"status": "ok"}\n'
    )
    pytester.makeini(
        "[pytest]\nasyncio_mode = auto\nasyncio_default_fixture_loop_scope = function\n"
    )

    result = pytester.runpytest("-q")

    result.assert_outcomes(passed=1)
