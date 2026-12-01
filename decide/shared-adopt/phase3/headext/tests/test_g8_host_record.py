import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "cycle6"))
import headext_pod_g8 as D


def test_host_record_line():
    rec = {"id": "p1", "machineId": "m9", "machine": {"podHostId": "p1-64410", "dataCenterId": "EU-RO-1", "location": "RO", "gpuDisplayName": "RTX PRO 6000"}}
    assert D.host_record_line(rec) == "HOST RECORD machineId=m9 podHostId=p1-64410 dataCenterId=EU-RO-1 location=RO gpu=RTX_PRO_6000"


def test_host_record_missing_machine():
    assert D.host_record_line({"id": "p1", "machineId": None, "machine": None}).startswith("HOST RECORD machineId=None podHostId=None dataCenterId=None")


def test_host_record_unavailable():
    assert D.host_record_line(None, RuntimeError("HTTP 400")) .startswith("HOST RECORD unavailable: RuntimeError('HTTP 400')")
    assert D.host_record_line(None) == "HOST RECORD unavailable: no pod record"


def test_host_query_separate_from_a32_check():
    src = open(D.__file__).read()
    a32 = 'rec = gq("query($p: PodFilter) { pod(input: $p) { id podType machine { secureCloud } } }"'
    assert a32 in src
    i = src.index(a32); j = src.index("log(host_record_line(rp.gql(HOST_RECORD_Q")
    assert i < j and 'raise RuntimeError("pod is not on-demand SECURE (A32)")' in src[i:j]
    assert "except Exception as e: log(host_record_line(None, e))" in src[j:j + 200]
