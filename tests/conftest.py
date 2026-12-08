"""Pin the shadow arm's clock for the shadow tests: their fixtures use fixed 8 Dec 2026 times, and the
non-replay rule refuses an entry stamped more than 10 minutes after the clock."""
import pytest
from killswarm import shadow

@pytest.fixture(autouse=True)
def _pin_shadow_clock(request, monkeypatch):
    if request.module.__name__.split(".")[-1] in ("test_shadow", "test_audit_shadow"):
        monkeypatch.setattr(shadow, "_now", lambda: "2026-12-08T15:00:00+00:00")
