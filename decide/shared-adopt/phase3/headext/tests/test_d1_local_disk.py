#!/usr/bin/env python3
"""Offline tests for the R-96 D1 local-disk draft, updated for R-97. Imports stubs only; no RunPod, SSH or VPS."""
import ast, hashlib, io, json, os, shlex, subprocess, sys, tarfile, tempfile, time, types, unittest
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent.parent
DRIVER = HERE / "headext_pod_train_d1.py"
PIPELINE = HERE / "pack" / "pod_pipeline_hx_d1.sh"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load_driver():
    rp = types.ModuleType("rp")
    a = types.ModuleType("headext_pod_a25")
    a.sha = sha
    saved = {k: sys.modules.get(k) for k in ("rp", "headext_pod_a25")}
    sys.modules["rp"] = rp
    sys.modules["headext_pod_a25"] = a
    sys.path.insert(0, str(HERE))
    m = types.ModuleType("d1_under_test")
    m.__file__ = str(DRIVER)
    try:
        exec(compile(DRIVER.read_text(), str(DRIVER), "exec"), m.__dict__)
    finally:
        sys.path.remove(str(HERE))
        for k, v in saved.items():
            if v is None:
                sys.modules.pop(k, None)
            else:
                sys.modules[k] = v
    return m


class D1Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="d1-test-")
        self.t = Path(self.tmp.name)
        self.pod = self.t / "pod"
        self.box = self.t / "box"
        self.vps = self.t / "vps"
        self.pod.mkdir()
        self.m = load_driver()
        self.R = "hx-s999"

    def tearDown(self):
        self.tmp.cleanup()

    def put(self, rel, data="data"):
        p = self.pod / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(data)
        return p

    def bash(self, script):
        return subprocess.run(["bash", "-c", script], capture_output=True, text=True)

    def make_artifacts(self):
        R = self.R
        A = f"avg-{R}-ge2.0"
        for p in (f"out/raw/{R}/val.jsonl", f"out/raw-avg/{R}/{A}/val.jsonl",
                  f"out/avg-meta/{A}.average-meta.json", f"keep/{R}-final/model.bin", f"keep/{A}/model.bin",
                  f"logs/train-{R}.log", f"logs/training-meta-{R}.json", f"logs/loss_curve-{R}.jsonl",
                  f"logs/infer-{R}.log", f"logs/avg-{R}.log", f"logs/infer-avg-{R}.log"):
            self.put(p, p)
        self.put(f"out/raw-avg/{R}/.done", "")
        keep = self.pod / "keep"
        (keep / f"{R}-final.sha256").write_text(
            "".join(f"{sha(p)}  {p.relative_to(keep)}\n" for p in sorted(keep.rglob("*")) if p.is_file()))
        small = [p for folder in ("out", "logs") for p in sorted((self.pod / folder).rglob("*")) if p.is_file()]
        small.append(keep / f"{R}-final.sha256")
        (self.pod / f"out/{R}.sha256").write_text(
            "".join(f"{sha(p)}  {p.relative_to(self.pod)}\n" for p in small))

    def pipeline_tail(self):
        s = PIPELINE.read_text()
        start = s.index("    # R-96: verify this seed's artifacts")
        end = s.index('    echo "RUN_DONE_$R')
        return subprocess.run(
            ["bash", "-c", "set -uxo pipefail\nR=hx-s999; A=avg-hx-s999-ge2.0\n" + s[start:end]],
            cwd=self.pod, capture_output=True, text=True)

    def archive_env(self):
        m = self.m
        tree = ast.parse(DRIVER.read_text())
        main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main")
        funcs = [n for n in main.body if isinstance(n, ast.FunctionDef)]
        events = []

        def local_sh(cmd, check=True, **kw):
            events.append(cmd)
            r = subprocess.run(cmd, shell=isinstance(cmd, str), capture_output=True, text=True, timeout=kw.get("timeout", 30))
            if check and r.returncode:
                raise RuntimeError(r.stderr or r.stdout or f"rc={r.returncode}")
            return r

        m.csh = local_sh
        m.A.VPSH = ["bash", "-c"]
        # The VPS command is a single argument, so bash -c executes it locally.
        env = dict(m.__dict__)
        env.update(PODW=str(self.pod), S=["bash", "-c"], OUT=str(self.box), VD=str(self.vps),
                   deadline=time.time() + 3600, pulled=set(), WDONE={}, res={"seeds": {"999": "running"}},
                   log=lambda *a: None)
        fake_time = types.SimpleNamespace(time=time.time, sleep=lambda _: None)
        env["time"] = fake_time
        exec(compile(ast.Module(body=funcs, type_ignores=[]), str(DRIVER), "exec"), env)
        return env, events

    def test_syntax_and_no_volume(self):
        subprocess.run(["bash", "-n", str(PIPELINE)], check=True)
        src = DRIVER.read_text()
        tree = ast.parse(src)
        inp = next(n.value for n in ast.walk(tree) if isinstance(n, ast.Assign)
                   and any(isinstance(t, ast.Name) and t.id == "inp" for t in n.targets))
        keys = {ast.literal_eval(k) for k in inp.keys}
        self.assertNotIn("networkVolumeId", keys)
        self.assertNotIn("volumeMountPath", keys)
        self.assertNotIn("--volume-id", src)
        self.assertNotIn("--delete-list", src)
        self.assertNotIn("/vol", PIPELINE.read_text())
        self.assertNotIn("rm -rf", self.m.local_prep_script(1))

    def test_declared_destinations(self):
        src = DRIVER.read_text()
        self.assertEqual(self.m.D1_BOX, "/workspace/headext-train/demo-d1")
        self.assertIn('VD = f"{A.VPSDIR}/train-demo-d1"', src)
        self.assertEqual(self.m.LOCAL_ROOT, "/root/hx")

    def test_args_and_pack(self):
        a = types.SimpleNamespace(name="hx-d1-test", seeds="999", train_sha="a" * 64, val_sha="b" * 64)
        self.m.validate_args(a)
        for field, value in (("name", "demo-d1"), ("name", "../x"), ("seeds", "998 999"), ("train_sha", "bad")):
            b = types.SimpleNamespace(**vars(a))
            setattr(b, field, value)
            with self.assertRaises(SystemExit):
                self.m.validate_args(b)
        self.m.CAP_USD = 2
        with self.assertRaises(SystemExit):
            self.m.validate_args(a)
        for source, ok in ((PIPELINE, True), (HERE / "pack/pod_pipeline_hx.sh", False)):
            pack = self.t / "pack.tgz"
            with tarfile.open(pack, "w:gz") as t:
                t.add(source, arcname="./pod_pipeline_hx.sh")
            if ok:
                self.m.check_pack_pipeline(pack)
            else:
                with self.assertRaises(SystemExit):
                    self.m.check_pack_pipeline(pack)

    def test_local_preparation(self):
        root = self.t / "local"
        self.m.LOCAL_MIN_TOTAL_GB = 0
        self.m.LOCAL_MIN_PER_SEED_GB = 0
        r = self.bash(self.m.local_prep_script(1, str(root)))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(all((root / x).is_dir() for x in ("keep", "out", "logs")))
        self.m.LOCAL_MIN_TOTAL_GB = 10 ** 12
        r = self.bash(self.m.local_prep_script(1, str(root)))
        self.assertEqual(r.returncode, 3)
        link = self.t / "link"
        link.symlink_to(root)
        self.assertEqual(self.bash(self.m.local_prep_script(1, str(link))).returncode, 4)

    def test_full_archive_and_corruption(self):
        self.make_artifacts()
        p = self.pipeline_tail()
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("LOCAL_OK_hx-s999", p.stdout)
        env, _ = self.archive_env()
        env["pull"](self.R)
        self.assertTrue(env["verified"](self.R))
        self.assertEqual(env["res"]["seeds"]["999"], "done_archived")
        (self.vps / self.R / "keep/hx-s999-final/model.bin").write_text("corrupt")
        self.assertFalse(env["verified"](self.R))
        env["pull"](self.R)
        self.assertTrue(env["verified"](self.R))

    def test_retry_then_success(self):
        self.make_artifacts()
        self.assertEqual(self.pipeline_tail().returncode, 0)
        env, _ = self.archive_env()
        original = env["verified"]
        calls = []

        def flaky(*args, **kw):
            calls.append(1)
            return False if len(calls) == 1 else original(*args, **kw)

        env["verified"] = flaky
        env["pull"](self.R)
        self.assertEqual(len(calls), 2)
        self.assertIn(self.R, env["pulled"])

    def test_persistent_failure_not_marked_archived(self):
        self.make_artifacts()
        self.assertEqual(self.pipeline_tail().returncode, 0)
        env, _ = self.archive_env()
        env["verified"] = lambda *a, **k: False
        with self.assertRaises(RuntimeError):
            env["pull"](self.R)
        self.assertNotIn(self.R, env["pulled"])

    def test_partial_failure_archive(self):
        self.put("logs/train-hx-s999.log", "training interrupted")
        self.put("logs/unrelated.log", "unrelated")
        env, _ = self.archive_env()
        env["archive_attempt"](self.R, partial=True, recovery_until=time.time() + 60)
        self.assertTrue(env["verified"](self.R, partial=True))
        self.assertEqual(env["res"]["seeds"]["999"], "partial_archived")
        self.assertFalse(env["verified"](self.R))
        self.assertFalse((self.box / self.R / "logs/unrelated.log").exists())
        self.put("ck/hx-s999/checkpoint/model.bin", "weights")
        env["archive_attempt"](self.R, partial=True, recovery_until=time.time() + 60)
        self.assertTrue((self.vps / self.R / "ck/hx-s999/checkpoint/model.bin").exists())

    def test_cap_usd_exactly_1_50(self):
        self.m.LOG = io.StringIO()
        self.assertEqual(self.m.CAP_USD, 1.5)
        self.assertEqual(self.m.apply_cap_usd(None), 1.5)
        self.assertEqual(self.m.apply_cap_usd(1.5), 1.5)
        for bad in (0.5, 1.0, 1.49, 1.51, 2.0, 0.0):
            self.m.CAP_USD = 1.5
            with self.assertRaises(SystemExit) as cm:
                self.m.apply_cap_usd(bad)
            self.assertIn("brief 3.7", str(cm.exception))
        a = types.SimpleNamespace(name="hx-d1-test", seeds="999", train_sha="a" * 64, val_sha="b" * 64)
        self.m.CAP_USD = 1.49
        with self.assertRaises(SystemExit) as cm:
            self.m.validate_args(a)
        self.assertIn("brief 3.7", str(cm.exception))

    def test_stop_line_95_aborts(self):
        self.assertEqual(self.m.STOP_LINE, 95.0)
        self.assertEqual(self.m.CEILING, 100.0)
        src = DRIVER.read_text()
        self.assertIn("R-69", src)
        self.assertIn('raise SystemExit("ABORT: would pass the $95 stop-and-report line, R-69")', src)
        self.assertNotIn("NOTE ($85 line", src)
        self.assertNotIn("STOP_LINE, CEILING = 85.0", src)

    def test_ledger_names_d1_pack(self):
        src = DRIVER.read_text()
        self.assertIn("D1 pack {a.pack_sha[:12]} 25 heads", src)
        self.assertIn("storage local", src)
        self.assertNotIn("data-v10 25 heads", src)

    def test_pipeline_executable_and_d1_pins(self):
        mode = subprocess.run(["git", "ls-files", "-s", "pack/pod_pipeline_hx_d1.sh"], cwd=HERE, capture_output=True, text=True, check=True).stdout
        self.assertTrue(mode.startswith("100755"), mode)
        pins_path = HERE / "HEADEXT-PINS-D1.json"
        pins = json.loads(pins_path.read_text())
        self.assertIn("R-96", pins["record"])
        self.assertIn("R-97", pins["record"])
        expected = {
            "headext_pod_train_d1.py",
            "pack/pod_pipeline_hx_d1.sh",
            "tests/test_d1_local_disk.py",
        }
        self.assertEqual(set(pins["files"]), expected)
        for rel, digest in pins["files"].items():
            self.assertEqual(sha(HERE / rel), digest, rel)
        self.m.A.PINS = str(HERE / "HEADEXT-PINS.json")
        self.assertEqual(self.m.d1_pin_mismatches(), [])
        fake = self.t / "pins"
        fake.mkdir()
        (fake / "HEADEXT-PINS.json").write_text((HERE / "HEADEXT-PINS.json").read_text())
        bad = json.loads(pins_path.read_text())
        bad["files"]["headext_pod_train_d1.py"] = "0" * 64
        (fake / "HEADEXT-PINS-D1.json").write_text(json.dumps(bad))
        self.m.HERE = str(fake)
        self.m.A.PINS = str(fake / "HEADEXT-PINS.json")
        mism = self.m.d1_pin_mismatches()
        self.assertIn("headext_pod_train_d1.py", mism)
        (fake / "HEADEXT-PINS-D1.json").unlink()
        self.assertTrue(any("HEADEXT-PINS-D1.json" in x for x in self.m.d1_pin_mismatches()))




if __name__ == "__main__":
    unittest.main(verbosity=2)
