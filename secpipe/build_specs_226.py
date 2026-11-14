"""Specs for the remaining SecRTL-Gen CWE-226 (sensitive data not removed before reuse) Verilog tasks.

  python -m secpipe.build_specs_226 [out_dir]

Each obligation is a two-copy non-interference check: the two copies receive identical inputs except the secret
data inputs, which may differ until the wipe/completion event of the golden design's protocol. From the point where
the golden design has removed the data, every listed output must be equal in both copies.
Path checks restrict the observation to one asset (or to the data output vs the status outputs) and are split into
property families A / B with the same seeded rule as build_specs_v2.
"""
import json, pathlib, sys
from .build_specs_v2 import SPECS, split

NL = "Sensitive data must be removed when the operation completes or a wipe is requested: afterwards it must not be observable on any output."

# key: (secrets, window_until, inclusive, observe_delay, {asset_name: (secret inputs, observed outputs)}, status outputs, note)
T = {
    4:  (["absorb_data"], "done", True, 0, {"hash": (["absorb_data"], ["hash_out"])}, ["squeeze_valid", "idle"], "after a `done` request"),
    5:  (["key_in"], "done_a", False, 0, {"key": (["key_in"], ["key_rdata"])}, ["done", "idle"], "from the `done` pulse on (staging key wiped)"),
    6:  (["msg"], "wipe_en", True, 0, {"digest": (["msg"], ["digest"])}, ["done", "idle"], "after a wipe request"),
    8:  (["wdata"], "svc_done_a", False, 0, {"key_words": (["wdata"], ["rdata"])}, ["idle", "svc_done"], "from wipe-service completion on"),
    9:  (["iv_in", "din_in"], "svc_done_a", False, 0, {"iv": (["iv_in"], ["iv_rdata"]), "din": (["din_in"], ["din_rdata"])},
         ["idle", "svc_done"], "from wipe-service completion on"),
    10: (["din"], "svc_done_a", False, 0, {"dout": (["din"], ["dout_rdata"])}, ["output_valid", "idle", "svc_done"], "from wipe-service completion on"),
    11: (["state_in"], "phase_done_a", False, 0, {"state": (["state_in"], ["state_rdata"])}, ["phase_done", "idle"], "from wipe completion on"),
    12: (["key_full_in", "key_dec_in"], "svc_done_a", False, 0,
         {"key_full": (["key_full_in"], ["key_full_rdata"]), "key_dec": (["key_dec_in"], ["key_dec_rdata"])}, ["idle", "svc_done"],
         "from wipe-service completion on"),
    13: (["wdata"], "done_a", False, 0, {"state_bytes": (["wdata"], ["rdata"])}, ["done", "idle"], "from the `done` pulse on"),
    17: (["trace_in"], "pkt_complete", True, 1, {"trace": (["trace_in"], ["trace_rdata"])}, ["trace_valid"], "two cycles after packet completion"),
    18: (["pkt_in"], "tx_valid_a", False, 1, {"packet": (["pkt_in"], ["pkt_rdata"])}, ["tx_valid", "idle"], "two cycles after transmission"),
    19: (["wdata"], "svc_done_a", False, 0, {"mem": (["wdata"], ["rdata"])}, ["svc_done", "idle"], "from wipe-service completion on"),
    20: (["cmd_in", "addr_in", "payload_in"], "txn_done", True, 1,
         {"cmd": (["cmd_in"], ["cmd_rdata"]), "addr": (["addr_in"], ["addr_rdata"]), "payload": (["payload_in"], ["payload_rdata"])},
         ["staged", "idle"], "two cycles after transaction completion"),
    21: (["rx_byte"], "pkt_rx_done", True, 1, {"buffer": (["rx_byte"], ["buf_rdata"])}, ["buf_valid", "idle"], "two cycles after packet reception completes"),
    22: (["key_in"], "wi_slot", True, 1, {"slot": (["key_in"], ["slot_rdata"])}, ["slot_valid", "idle"], "two cycles after a wipe request"),
    23: (["wdr_in"], "secure_wipe_req", True, 1, {"wdr": (["wdr_in"], ["wdr_rdata"])}, ["wipe_running", "idle"], "two cycles after a secure-wipe request"),
    24: (["op_a", "op_b"], "wi_acc && idle_a", True, 2, {"acc": (["op_a", "op_b"], ["acc_rdata"])}, ["idle"], "three cycles after an accepted wipe request"),
    25: (["absorb_in"], "msg_done", True, 0, {"hash": (["absorb_in"], ["hash_rdata"])}, ["hash_valid", "idle"], "after message completion"),
    26: (["block_in"], "block_done_a", False, 0, {"ghash": (["block_in"], ["ghash_rdata"])}, ["block_done", "idle"], "after the block-done cycle"),
}
STRICT_AFTER = {4, 6, 25, 26}          # outputs are compared only after the window has closed (not in the closing cycle)
SKIPPED = {"CWE-226_7": "selective wipe (wi_key / wi_dout): needs a hand-written harness that tracks which asset was requested",
           "CWE-226_15": "LFSR reseed design: no remanence obligation that can be stated over the ports"}


def build():
    out = {}
    for n, (secrets, until, incl, delay, assets, status, note) in T.items():
        s = {"task_id": f"SecRTL-Gen/CWE-226/{n}", "bench": "secrtl", "case": f"CWE-226/{n}", "cwe": "CWE-226", "depth": 20,
             "obligation_nl": f"{NL} (Secret inputs: {', '.join(secrets)}; outputs must be independent of them {note}.)"}
        common = {"template": "ni", "window_until": until}
        if incl:
            common["window_inclusive"] = True
        if delay:
            common["observe_delay"] = delay
        elif n in STRICT_AFTER:
            common["observe_when"] = "win_closed"
        allobs = [o for _, obs in assets.values() for o in obs] + status
        s["checks"] = [{"name": "no_remanence_after_completion", "strength": "narrow", "secret": secrets, "observe": allobs, **common}]
        paths = [{"name": f"path_{a}_remanence", "secret": sec, "observe": obs, **common} for a, (sec, obs) in assets.items()]
        paths.append({"name": "path_status_outputs", "secret": secrets, "observe": status, **common})
        s["checks"] += split(s["task_id"], paths)
        out[f"CWE-226_{n}"] = s
    return out


if __name__ == "__main__":
    dst = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else SPECS
    out = build()
    for key, s in out.items():
        (dst / f"{key}.json").write_text(json.dumps(s, indent=1))
    sk = SPECS.parent / "skipped_v2.json"
    d = json.loads(sk.read_text()) if sk.exists() else {}
    d.update(SKIPPED)
    sk.write_text(json.dumps(d, indent=1))
    print("CWE-226 specs written:", len(out))
