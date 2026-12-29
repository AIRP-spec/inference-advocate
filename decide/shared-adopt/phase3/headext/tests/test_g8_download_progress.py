import os, subprocess, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "cycle6"))
import headext_pod_g8 as D

M = 60
SAMPLE = "HUB 31000000000\nINC 30990000000\nXET 120000000\nAVAIL 185000000000\nPROCS 1\nDLLOG\nDownloading consolidated.safetensors:  64%|###  | 30.9G/48.0G\n"


def test_parse_probe():
    r = D.parse_dl_probe(SAMPLE)
    assert (r["hub"], r["inc"], r["xet"], r["avail"], r["procs"]) == (31000000000, 30990000000, 120000000, 185000000000, 1)
    assert "30.9G/48.0G" in r["tail"]


def test_parse_probe_empty_fields_default_zero():   # du on a missing dir prints nothing after the label
    r = D.parse_dl_probe("HUB\nINC\nXET\nAVAIL 5\nPROCS 0\nDLLOG\n")
    assert (r["hub"], r["inc"], r["xet"], r["avail"], r["procs"], r["tail"]) == (0, 0, 0, 5, 0, "")


def test_progress_line_throughput():
    r = D.parse_dl_probe(SAMPLE)
    t0 = 1000.0; t_pf = t0 + 2.8 * M; now = t0 + 21.5 * M          # the G4 attempt-1 observation
    line = D.dl_progress_line("mistral-small-3.2", r, now, t0, t_pf, prev=(now - 60, 31000000000 - 1_620_000_000))
    assert line.startswith("DL mistral-small-3.2 t+21.5 (18.7 min since prefetch): hub 31.00 GB")
    assert "avg 27.6 MB/s" in line and "last 27.0 MB/s" in line and "disk avail 185 GB" in line


def test_probe_cmd_runs_against_a_fake_cache():
    with tempfile.TemporaryDirectory() as td:
        cmd = D.dl_probe_cmd("m", "org/name").replace("/root", td)
        os.makedirs(f"{td}/hf/hub/models--org--name/blobs")
        open(f"{td}/hf/hub/models--org--name/blobs/x.incomplete", "wb").write(b"\0" * 4096)
        open(f"{td}/dl-m.log", "w").write("a\rprogress 1G/2G\rHF_TOKEN=secret\n")
        r = D.parse_dl_probe(subprocess.run(["bash", "-c", cmd], capture_output=True, text=True).stdout)
        assert r["hub"] >= 4096 and r["inc"] == 4096 and r["avail"] > 0 and r["procs"] == 0
        assert "progress 1G/2G" in r["tail"] and "secret" not in r["tail"]


def test_bounds_unchanged_and_logging_wired():
    assert D.DOWNLOAD_BOUND_MIN == {"seed-oss-36b": 20, "nemotron-3-super": 25} and D.WRITER_DOWNLOAD_BOUND_MIN == 15
    src = open(D.__file__).read()
    i = src.index("if download_stalled(k, time.time(), t0, False):")
    seg = src[i:i + 400]
    assert seg.index("dl_progress(k, prev, final=True)") < seg.index('raise RuntimeError(f"download stalled {k}")')
    assert "prev = dl_progress(k, prev)" in src and "pf_t[k] = time.time()" in src
