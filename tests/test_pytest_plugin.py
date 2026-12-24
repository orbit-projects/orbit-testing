"""Application-level pytest fixture integration tests."""


def test_plugin_runs_a_composed_application_with_config_and_dependencies(pytester) -> None:
    """The public fixture exposes configured app behavior through request-scoped dependencies."""
    pytester.makeconftest(
        'pytest_plugins = ["orbit_testing.pytest_plugin"]\n'
        "import pytest\n"
        "from orbit import Application, ApplicationConfig\n"
        "from orbit.asgi import Response\n"
        "@pytest.fixture\n"
        "def orbit_application():\n"
        '    app = Application(ApplicationConfig(name="shop", environment="testing"))\n'
        '    app.container.register_instance("app-name", app.config.application.name)\n'
        '    @app.router.route("/health", name="health")\n'
        "    async def health(request):\n"
        '        name = await request.container.aresolve("app-name")\n'
        '        return Response.json({"status": "ok", "name": name, '
        '"environment": app.config.application.environment})\n'
        "    return app\n"
    )
    pytester.makepyfile(
        "import pytest\n"
        "@pytest.mark.asyncio\n"
        "async def test_health(orbit_client):\n"
        '    response = await orbit_client.request("GET", "/health")\n'
        "    assert response.status == 200\n"
        '    assert response.json() == {"status": "ok", "name": "shop", '
        '"environment": "testing"}\n'
    )
    pytester.makeini(
        "[pytest]\nasyncio_mode = auto\nasyncio_default_fixture_loop_scope = function\n"
    )

    result = pytester.runpytest("-q")

    result.assert_outcomes(passed=1)


def test_orbit_client_fixture_cleans_up_when_application_test_fails(pytester) -> None:
    """The fixture still shuts down Orbit plugins after an assertion failure."""
    pytester.makeconftest(
        'pytest_plugins = ["orbit_testing.pytest_plugin"]\n'
        "import pytest\n"
        "from pathlib import Path\n"
        "from orbit import Application, ApplicationConfig\n"
        "from orbit.asgi import Response\n"
        "from orbit.plugins import Plugin, PluginMetadata\n"
        "shutdown_marker = Path(__file__).with_name('shutdown.marker')\n"
        "class CleanupProbe(Plugin):\n"
        "    metadata = PluginMetadata(name='orbit-cleanup-probe', version='1.0.0')\n"
        "    async def deactivate(self):\n"
        "        shutdown_marker.write_text('deactivated')\n"
        "@pytest.fixture\n"
        "def orbit_application():\n"
        "    app = Application(ApplicationConfig(name='cleanup-probe'))\n"
        "    app.register_plugin(CleanupProbe())\n"
        "    @app.router.route('/ready', name='ready')\n"
        "    async def ready(request):\n"
        "        return Response.text('ready')\n"
        "    return app\n"
    )
    pytester.makepyfile(
        "async def test_failing_assertion(orbit_client):\n"
        "    response = await orbit_client.request('GET', '/ready')\n"
        "    assert response.body == b'ready'\n"
        "    assert False, 'simulated application assertion failure'\n"
    )
    pytester.makeini(
        "[pytest]\nasyncio_mode = auto\nasyncio_default_fixture_loop_scope = function\n"
    )

    result = pytester.runpytest("-q", "--tb=no")

    result.assert_outcomes(failed=1)
    assert (pytester.path / "shutdown.marker").read_text() == "deactivated"
