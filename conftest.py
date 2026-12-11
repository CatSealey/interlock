"""Root pytest configuration.

The shared fixtures previously lived in tests/fixtures/conftest.py, a *sibling*
of tests/unit and tests/integration rather than an ancestor. A conftest only
applies to its own directory and below, so those fixtures were invisible to the
test packages that relied on them — every test needing them errored.

They now live in tests/fixtures/shared_fixtures.py as a plain module and are
registered here as a plugin, which makes them available everywhere. Keeping them
in a conftest *and* registering it as a plugin would double-register it.

pytest_plugins is only honoured in the rootdir conftest, which is why this file
sits at the project root rather than under tests/.
"""

pytest_plugins = ["tests.fixtures.shared_fixtures"]
