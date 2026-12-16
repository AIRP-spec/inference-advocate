import hashlib, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "cycle6"))
import pytest
import headext_pod_g8 as D

HX = Path(__file__).resolve().parent.parent
PINNED = "e37e4fae6915"


def test_topup_path_resolves_from_any_cwd(tmp_path, monkeypatch):
    # R-38 item 1: the G6 attempt 1 failure was a relative path read from phase3/ but passed on to a cwd=headext/ subprocess
    phase3 = HX.parent
    rel = os.path.relpath(HX / "cycle6" / "topup-g6.json", phase3)
    for cwd in (phase3, tmp_path, HX / "cycle6"):
        monkeypatch.chdir(cwd)
        r = D.resolve_topup(os.path.relpath(HX / "cycle6" / "topup-g6.json", cwd))
        assert os.path.isabs(r) and os.path.exists(r)
        h = hashlib.sha256(open(r, "rb").read()).hexdigest()
        assert h.startswith(PINNED) and h == D.sha(r)
    assert D.resolve_topup(None) is None
    assert rel == "headext/cycle6/topup-g6.json"
