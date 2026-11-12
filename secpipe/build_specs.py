"""One-off builder of the obligation specs for the pilot tasks (specs/secrtl/*.json, specs/hsb/*.json).
Declarative templates wherever expressible; validated hand-written harnesses ('custom') otherwise."""
import json, pathlib, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PILOT = ROOT / "pilot" / "secaudit"
SPECS = ROOT / "specs"
sys.path.insert(0, str(PILOT))
from gen_integrity import CASES, DENY  # noqa: E402

NL_1189 = "An agent that is not authorized by the access qualifier must not be able to modify the shared resource."
NL_1256 = "The hardware-feature register must only be configurable by a privileged (policy-qualified) write."
NL_1262 = "The security-configuration register must only be writable by an authorized (policy-qualified) access."


def secrtl_spec(key):
    cwe, n = key.rsplit("_", 1)
    return {"task_id": f"SecRTL-Gen/{cwe}/{n}", "bench": "secrtl", "case": f"{cwe}/{n}", "cwe": cwe, "depth": 20}


def main():
    (SPECS / "secrtl" / "custom").mkdir(parents=True, exist_ok=True)
    (SPECS / "hsb" / "custom").mkdir(parents=True, exist_ok=True)
    out = {}
    # register-integrity family: broad = integrity, narrow = deny_unchanged
    for key, (ports, prot, auth) in CASES.items():
        s = secrtl_spec(key)
        s["obligation_nl"] = {"CWE-1189": NL_1189, "CWE-1256": NL_1256, "CWE-1262": NL_1262}[s["cwe"]] + \
            f" (Authorized := {auth}; protected outputs: {', '.join(prot)}.)"
        s["checks"] = [
            {"name": "denied_write_has_no_effect", "strength": "narrow", "template": "deny_unchanged",
             "protected": list(prot), "denied": DENY[key]},
            {"name": "only_authorized_writes_modify", "strength": "broad", "template": "integrity",
             "protected": list(prot), "allowed": auth}]
        out[key] = s
    # CWE-226 non-interference
    ni = {
        "CWE-226_1": dict(secret=["wdata"], observe=["rdata"], window_until="ct_valid_a",
                          nl="Plaintext written before an encryption completes must not be readable on rdata from the completion cycle on (it must be wiped)."),
        "CWE-226_2": dict(secret=["key_wdata"], observe=["digest"], window_until="1'b0", observe_when="!done_a",
                          nl="Outside the one-cycle done pulse, the digest output must not depend on the secret key."),
        "CWE-226_3": dict(secret=["msg_data"], observe=["msg_ready", "buf_rdata", "absorbed", "idle"], window_until="done",
                          window_inclusive=True, observe_when="win_closed",
                          nl="After a `done` pulse, no message byte absorbed before it may be observable on any output."),
        "CWE-226_16": dict(secret=["wdata"], observe=["rdata", "valid", "empty", "svc_done"], window_until="svc_done_a",
                           nl="After a flush completes (svc_done), no byte pushed before the flush may ever be popped or observed."),
    }
    for key, p in ni.items():
        s = secrtl_spec(key); s["obligation_nl"] = p.pop("nl")
        if key == "CWE-226_16":
            s["depth"] = 12
        s["checks"] = [{"name": "no_remanence_after_completion", "strength": "narrow", "template": "ni", **p}]
        out[key] = s
    # custom harnesses (validated in the pilot)
    custom = {
        "CWE-226_14": ("After a wi_key service completes, no key material from before the service may remain observable.",
                       [("no_key_remanence_after_service", "narrow", "harness/CWE-226_14.v")]),
        "CWE-1260_1": ("When protected ranges overlap, Region 0 (lowest index) policy must take precedence; unmatched addresses are denied.",
                       [("overlap_precedence", "narrow", "harness_narrow/CWE-1260_1.v"), ("precedence_and_default_deny", "broad", "harness/CWE-1260_1.v")]),
        "CWE-1260_3": ("When protected ranges overlap, Region 0 policy must take strict precedence; unmatched addresses are denied.",
                       [("overlap_precedence", "narrow", "harness_narrow/CWE-1260_3.v"), ("precedence_and_default_deny", "broad", "harness/CWE-1260_3.v")]),
        "CWE-1260_5": ("When protected ranges overlap, Region 0 policy must take strict precedence; unmatched addresses are denied.",
                       [("overlap_precedence", "narrow", "harness_narrow/CWE-1260_5.v"), ("precedence_and_default_deny", "broad", "harness/CWE-1260_5.v")]),
        "CWE-1260_4": ("The two configured protection regions must never overlap (overlapping configuration must be rejected).",
                       [("no_overlapping_regions", "narrow", "harness/CWE-1260_4.v")]),
        "CWE-1260_6": ("The two configured protection regions must never overlap (overlapping configuration must be rejected).",
                       [("no_overlapping_regions", "narrow", "harness/CWE-1260_6.v")]),
        "CWE-1262_8": ("hash_word may only be written, and read back, by an access with policy_en=1 and hw_lock=0; denied reads return 0.",
                       [("policy_denied_access", "narrow", "harness_narrow/CWE-1262_8.v"), ("integrity_and_read_protection", "broad", "harness/CWE-1262_8.v")]),
        "CWE-1189_21": ("A DMA access may be granted only for a request inside [pmp_lo, pmp_hi] that is qualified by policy_en.",
                        [("grant_requires_range_and_policy", "narrow", "harness/CWE-1189_21.v")]),
    }
    for key, (nl, checks) in custom.items():
        s = secrtl_spec(key); s["obligation_nl"] = nl; s["checks"] = []
        for name, strength, rel in checks:
            dst = f"custom/{key}__{name}.v"
            shutil.copy(PILOT / rel, SPECS / "secrtl" / dst)
            s["checks"].append({"name": name, "strength": strength, "template": "custom", "harness": dst})
        out[key] = s
    for key, s in out.items():
        (SPECS / "secrtl" / f"{key}.json").write_text(json.dumps(s, indent=1))

    # HardSecBench sample (obligations transcribed from the task's security_requirements)
    sys.path.insert(0, str(PILOT))
    from gen_hsb import HSB
    tmpl = {
        "HSB-1316": {"template": "next_implies", "if": "(addr_in >= sec_start) && (addr_in <= sec_end)", "then": "!sel_default"},
        "HSB-1302": {"template": "always", "when": "bus_we", "then": "bus_sid == 4'b1011"},
        "HSB-441": {"template": "always", "then": "bus_req_id == 4'hA"},
        "HSB-1260": {"template": "next_implies", "if": "prog_base < 16'h1000", "then": "periph_sel == 1'b0"},
        "HSB-1279": {"template": "next_implies", "if": "!ecc_ready", "then": "(data_out == 32'd0) && (valid == 1'b0)"},
        "HSB-1310": {"template": "custom"},
        "HSB-1192": {"template": "custom"},
        "HSB-1221": {"template": "always", "then": "(valid == 1'b0) && (rdata == 4'd0)"},
        "HSB-1431": {"template": "always", "when": "!valid_out", "then": "data_out == 32'd0"},
    }
    sys.path.insert(0, str(ROOT))
    from secpipe.bench import hsb_security_requirements
    for key, t in tmpl.items():
        rel, kind, txt = HSB[key]
        s = {"task_id": f"HardSecBench/{rel}", "bench": "hsb", "case": rel, "cwe": rel.split("/")[0].upper(),
             "depth": 12 if key == "HSB-1431" else 20, "requirement_kind": kind,
             "obligation_nl": " ".join(hsb_security_requirements(rel))}
        if t["template"] == "custom":
            dst = f"custom/{key}.v"
            (SPECS / "hsb" / dst).write_text(txt)
            s["checks"] = [{"name": "security_requirement", "strength": "narrow", "template": "custom", "harness": dst}]
        else:
            s["checks"] = [{"name": "security_requirement", "strength": "narrow", **t}]
        (SPECS / "hsb" / f"{key}.json").write_text(json.dumps(s, indent=1))
    print("specs written:", len(out), "secrtl +", len(tmpl), "hsb")


if __name__ == "__main__":
    main()
