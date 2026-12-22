# Copyright 2026-present Orbit Contributors.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Opt-in pytest fixtures for composed Orbit application tests.

Enable these fixtures in an application's ``tests/conftest.py`` with
``pytest_plugins = ["orbit_testing.pytest_plugin"]``. Applications should override
``orbit_application`` or ``orbit_asgi_application`` with their real composition root.
"""

from collections.abc import AsyncIterator

import pytest
import pytest_asyncio
from orbit import Application, ApplicationConfig
from orbit.asgi import ASGIApplication

from orbit_testing.client import TestClient


@pytest.fixture
def orbit_application() -> Application:
    """Return a fresh minimal Orbit application for tests that override its composition.

    Application projects should override this fixture in their own ``conftest.py`` to install
    their routes, plugins, configuration, and dependencies.
    """
    return Application(ApplicationConfig(name="orbit-test"))


@pytest.fixture
def orbit_asgi_application(orbit_application: Application) -> ASGIApplication:
    """Adapt the test's Orbit application through Core's public ASGI boundary."""
    return ASGIApplication(orbit_application)


@pytest_asyncio.fixture
async def orbit_client(orbit_asgi_application: ASGIApplication) -> AsyncIterator[TestClient]:
    """Yield an isolated in-process client with application lifespan managed for one test.

    The application is started before the test and shut down after it, including when an
    assertion fails. Each function-scoped fixture invocation gets a fresh client lifecycle.
    """
    async with TestClient(orbit_asgi_application) as client:
        yield client
