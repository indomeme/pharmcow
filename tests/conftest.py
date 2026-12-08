import os
import tempfile

# Must be set before importing pharmcow.settings or pharmcow.api.app.
os.environ.setdefault(
    "PHARMCOW_DATA_DIR",
    tempfile.mkdtemp(prefix="pharmcow-tests-"),
)
