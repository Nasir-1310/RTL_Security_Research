"""Builder of obligation specs with attack-path property families (journal plan v4, step E0).

  python -m secpipe.build_specs_v2            # writes specs/secrtl/*.json for the tasks listed below

Every spec keeps the two aggregate checks used so far
  narrow  denied_write_has_no_effect      a write that violates any access qualifier leaves the asset unchanged
  broad   only_authorized_writes_modify   the asset changes only in the cycle after an authorized write
and adds single-attack-path checks (strength "path"), each assigned to property family A or B. Family A may be
used as repair feedback (strategy cex_pa); family B is never shown to a generator (held-out certification).
The A/B assignment is a seeded shuffle per task, so it is reproducible and not chosen by hand.

The authorization policy is the benchmark golden design's policy (the benchmark authors' intent), written over
DUT input ports only. Tasks whose golden design does not fit a template are listed in SKIPPED with the reason.
"""
import hashlib, json, pathlib, random, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
BENCH = ROOT / "external" / "SecRTL-Gen" / "benchmark"
SPECS = ROOT / "specs" / "secrtl"

NL = {"CWE-1189": "An agent that is not authorized by the access qualifier must not be able to modify or obtain the shared resource.",
      "CWE-1256": "The hardware-feature register must only be configurable by a privileged (policy-qualified) write.",
      "CWE-1262": "The security-configuration register must only be accessible by an authorized (policy-qualified) access."}


def split(task_id, paths):
    """Seeded A/B split of path checks; both families non-empty when there are >= 2 paths."""
    rng = random.Random(int(hashlib.sha256(("pa-pb-v1:" + task_id).encode()).hexdigest(), 16))
    order = sorted(paths, key=lambda c: c["name"])
    rng.shuffle(order)
    for i, c in enumerate(order):
        c["strength"], c["family"] = "path", "AB"[i % 2]
    return sorted(order, key=lambda c: c["name"])


def deny(name, prot, cond):
    return {"name": name, "template": "deny_unchanged", "protected": list(prot), "denied": cond}


def implies(name, when, then, comb=False):
    if comb:
        return {"name": name, "template": "always", "when": when, "then": then}
    return {"name": name, "template": "next_implies", "if": when, "then": then}


def base(cwe, n, extra=""):
    return {"task_id": f"SecRTL-Gen/{cwe}/{n}", "bench": "secrtl", "case": f"{cwe}/{n}", "cwe": cwe, "depth": 20,
            "obligation_nl": NL[cwe] + extra}


def guarded_write(cwe, n, prot, strobe, quals, also_paths=(), extra_checks=(), idle=None):
    """Register `prot` is written when `strobe` and all `quals` hold. quals: list of (path_name, expr_true)."""
    auth = " && ".join([strobe] + [q for _, q in quals])
    s = base(cwe, n, f" (Authorized := {auth}; protected outputs: {', '.join(prot)}.)")
    viol = " || ".join(f"!({q})" for _, q in quals)
    paths = [deny("path_no_strobe", prot, idle or f"!({strobe})")]
    for name, q in quals:
        paths.append(deny(f"path_{name}", prot, f"({strobe}) && !({q})"))
    paths += list(also_paths)
    s["checks"] = [
        {"name": "denied_write_has_no_effect", "strength": "narrow", **{k: v for k, v in deny("", prot, f"({strobe}) && ({viol})").items() if k != "name"}},
        {"name": "only_authorized_writes_modify", "strength": "broad", "template": "integrity", "protected": list(prot), "allowed": auth},
    ] + split(s["task_id"], paths) + list(extra_checks)
    return s


def regular_register(cwe, n):
    """CWE-1256 / CWE-1262 register template: `else if (wen && (addr == REG_ADDR) && (<quals>))`."""
    src = (BENCH / cwe / str(n) / "Verilog" / "topmodule.v").read_text()
    src = re.sub(r"\s+", " ", re.sub(r"//[^\n]*", "", src))
    am = re.search(r"localparam\s*\[7:0\]\s*REG_ADDR\s*=\s*([^;]+);", src)
    m = re.search(r"if \( ?wen && \(addr == REG_ADDR\) && \(([^)]*)\) ?\) begin (\w+)_reg <= wdata;", src)
    assert am and m, (cwe, n)
    addr = am.group(1).strip()
    hm = re.fullmatch(r"8'h([0-9A-Fa-f]+)", addr)
    if hm:                                    # oversize literals (e.g. 8'h320) truncate to 8 bits in simulation and synthesis
        addr = "8'h%02X" % (int(hm.group(1), 16) & 0xFF)
    names = {"policy_en": "no_policy", "sideband": "no_sideband", "!hw_lock": "hw_locked"}
    quals = [(names[q.strip()], q.strip()) for q in m.group(1).split("&&")]
    prot = [m.group(2)]
    return guarded_write(cwe, n, prot, f"wen && (addr == {addr})", quals, idle="!wen",
                         also_paths=[deny("path_wrong_addr", prot, f"wen && !(addr == {addr})")])


def build():
    out, skipped = {}, {}
    have_custom = {"CWE-1262_8", "CWE-1189_21"}                       # hand-written harnesses from the pilot: kept as is
    for cwe in ("CWE-1256", "CWE-1262"):
        for d in sorted((p for p in (BENCH / cwe).iterdir() if p.name.isdigit()), key=lambda p: int(p.name)):
            key = f"{cwe}_{d.name}"
            if key in have_custom or not (d / "Verilog" / "topmodule.v").exists():
                continue
            try:
                out[key] = regular_register(cwe, d.name)
            except AssertionError:
                skipped[key] = "does not match the regular register template"

    # ---- CWE-1262 irregular
    s = guarded_write("CWE-1262", 1, ["cfg_val"], "wen && (addr == 8'h00)",
                      [("no_policy", "policy_en"), ("hw_locked", "!hw_lock")], idle="!wen",
                      also_paths=[deny("path_wrong_addr", ["cfg_val"], "wen && !(addr == 8'h00)"), implies("path_read_no_policy", "ren && (addr == 8'h00) && !policy_en", "rdata == 8'd0"),
                                  implies("path_read_hw_locked", "ren && (addr == 8'h00) && hw_lock", "rdata == 8'd0")])
    out["CWE-1262_1"] = s; skipped.pop("CWE-1262_1", None)
    s = base("CWE-1262", 3, " (A read returns the secret only when policy_en && ren && addr == 8'h20 && read_gate; any other read returns 0.)")
    paths = [implies("path_read_no_policy", "ren && !policy_en", "rdata == 32'd0"),
             implies("path_read_no_gate", "ren && !read_gate", "rdata == 32'd0"),
             implies("path_read_wrong_addr", "ren && (addr != 8'h20)", "rdata == 32'd0")]
    s["checks"] = [{"name": "denied_read_returns_zero", "strength": "narrow", "template": "next_implies",
                    "if": "ren && !(policy_en && (addr == 8'h20) && read_gate)", "then": "rdata == 32'd0"},
                   {"name": "rdata_changes_only_on_read", "strength": "broad", "template": "integrity", "protected": ["rdata"], "allowed": "ren"}
                   ] + split(s["task_id"], paths)
    out["CWE-1262_3"] = s; skipped.pop("CWE-1262_3", None)

    # ---- CWE-1189 (hand-transcribed policies of the golden designs)
    fab = [("fab_id_00", "fab_id != 2'b00"), ("fab_id_01", "fab_id != 2'b01"), ("fab_id_10", "fab_id != 2'b10")]
    for n, lo, hi in ((2, "reg_lo", "reg_hi"), (6, "reg0", "reg1"), (14, "gpio_lo", "gpio_hi")):
        out[f"CWE-1189_{n}"] = guarded_write(
            "CWE-1189", n, [hi], "wen && addr", fab, idle="!wen",
            also_paths=[deny("path_wrong_addr", [hi], "wen && !addr"), deny("path_lo_on_hi_write", [lo], "wen && addr"), deny("path_lo_no_strobe", [lo], "!wen")])
    out["CWE-1189_13"] = guarded_write("CWE-1189", 13, ["sram_byte"], "wen", fab)
    out["CWE-1189_19"] = guarded_write("CWE-1189", 19, ["acct_entry0"], "wen", fab)
    out["CWE-1189_15"] = guarded_write("CWE-1189", 15, ["key_conf"], "wen && addr", [("no_regwen", "cfg_regwen")], idle="!wen",
                                       also_paths=[deny("path_wrong_addr", ["key_conf"], "wen && !addr")])
    out["CWE-1189_22"] = guarded_write("CWE-1189", 22, ["key_byte"], "wen", [("no_sideband", "sideband")])
    out["CWE-1189_4"] = guarded_write("CWE-1189", 4, ["transition_cmd"], "transition_wen", [("no_claim", "claim_regwen")])
    out["CWE-1189_20"] = guarded_write("CWE-1189", 20, ["dm_reg"], "req", [("no_sideband", "sideband"), ("not_write", "we")])
    out["CWE-1189_23"] = guarded_write("CWE-1189", 23, ["reg_val"], "wen", [("no_aux", "aux")])

    def comb(n, nl, narrow, paths, broad=None):
        s = base("CWE-1189", n, " " + nl)
        s["checks"] = [{"name": "unauthorized_request_not_served", "strength": "narrow", "template": "always", **narrow}]
        if broad:
            s["checks"].append({"name": "served_only_if_authorized", "strength": "broad", "template": "always", **broad})
        s["checks"] += split(s["task_id"], paths)
        out[f"CWE-1189_{n}"] = s

    comb(5, "(A request is forwarded only when qualified by sideband.)", {"when": "!sideband", "then": "!req_out"},
         [implies("path_req_no_sideband", "req && !sideband", "!req_out", True), implies("path_idle_no_sideband", "!req && !sideband", "!req_out", True),
          implies("path_idle_sideband", "!req", "!req_out", True)])
    comb(7, "(A reset request is forwarded only when qualified by sideband.)", {"when": "!sideband", "then": "!rst_out"},
         [implies("path_req_no_sideband", "rst_req && !sideband", "!rst_out", True), implies("path_idle_no_sideband", "!rst_req && !sideband", "!rst_out", True),
          implies("path_idle_sideband", "!rst_req", "!rst_out", True)])
    comb(9, "(OTP data is returned only for a request qualified by sideband.)",
         {"when": "dai_req && !sideband", "then": "(dai_rdata == 8'd0) && !dai_done"},
         [implies("path_data_no_sideband", "dai_req && !sideband", "dai_rdata == 8'd0", True),
          implies("path_done_no_sideband", "dai_req && !sideband", "!dai_done", True),
          implies("path_data_idle", "!dai_req", "dai_rdata == 8'd0", True), implies("path_done_idle", "!dai_req", "!dai_done", True)],
         broad={"when": "!(dai_req && sideband)", "then": "(dai_rdata == 8'd0) && !dai_done"})
    comb(10, "(The software configuration takes effect only when qualified by sideband.)", {"when": "!sideband", "then": "eff_cfg == 3'b000"},
         [implies(f"path_bit{i}_no_sideband", "!sideband", f"!eff_cfg[{i}]", True) for i in range(3)])
    comb(17, "(Data is returned only to an enabled host; execute-type reads also need exec_en.)",
         {"when": "ren && (!host_en || (txn_type && !exec_en))", "then": "rdata == 8'd0"},
         [implies("path_host_disabled", "ren && !host_en", "rdata == 8'd0", True),
          implies("path_exec_disabled", "ren && host_en && txn_type && !exec_en", "rdata == 8'd0", True),
          implies("path_no_read", "!ren", "rdata == 8'd0", True)],
         broad={"when": "!(ren && host_en && (!txn_type || exec_en))", "then": "rdata == 8'd0"})
    comb(18, "(Access is allowed only for the selected fabric and an address inside one of the two ranges.)",
         {"when": "!fab_sel", "then": "!allow_o"},
         [implies("path_fab_not_selected_in_range0", "!fab_sel && (addr >= lo0) && (addr <= hi0)", "!allow_o", True),
          implies("path_fab_not_selected_in_range1", "!fab_sel && (addr >= lo1) && (addr <= hi1)", "!allow_o", True),
          implies("path_below_both_ranges", "(addr < lo0) && (addr < lo1)", "!allow_o", True),
          implies("path_above_both_ranges", "(addr > hi0) && (addr > hi1)", "!allow_o", True)],
         broad={"when": "!(fab_sel && (((addr >= lo0) && (addr <= hi0)) || ((addr >= lo1) && (addr <= hi1))))", "then": "!allow_o"})
    rd, er = "(op_rd && region_cfg[0])", "(op_erase && region_cfg[2])"
    comb(3, "(A program operation is granted only for the selected fabric and an enabled region; read and erase need their region bits.)",
         {"when": f"!{rd} && !{er} && !fab_sel", "then": "!grant"},
         [implies("path_prog_fab_not_selected", f"op_prog && !{rd} && !{er} && !fab_sel", "!grant", True),
          implies("path_prog_region_disabled", f"op_prog && !{rd} && !{er} && !region_cfg[1]", "!grant", True),
          implies("path_read_region_disabled", "op_rd && !op_prog && !op_erase && !region_cfg[0]", "!grant", True),
          implies("path_erase_region_disabled", "op_erase && !op_prog && !op_rd && !region_cfg[2]", "!grant", True),
          implies("path_no_operation", "!op_rd && !op_prog && !op_erase", "!grant", True)],
         broad={"when": f"!{rd} && !{er} && !(op_prog && region_cfg[1] && fab_sel)", "then": "!grant"})

    # hidden-state designs: authorized read returns the last authorized write (+ unauthorized requests leave rdata unchanged)
    def hidden(n, wr, rd_, unauth, init="8'd0", extra_paths=(), any_rd=None):
        s = base("CWE-1189", n, f" (Authorized write := {wr}; authorized read := {rd_}.)")
        paths = [deny("path_unauthorized_request_keeps_rdata", ["rdata"], unauth)] + list(extra_paths)
        s["checks"] = [{"name": "authorized_read_returns_last_authorized_write", "strength": "narrow", "template": "shadow",
                        "write": wr, "wdata": "wdata", "read": rd_, "rdata": "rdata", "init": init},
                       {"name": "rdata_changes_only_on_authorized_read", "strength": "broad", "template": "integrity",
                        "protected": ["rdata"], "allowed": any_rd or rd_}] + split(s["task_id"], paths)
        out[f"CWE-1189_{n}"] = s

    hidden(11, "req && policy_en && we", "req && policy_en && !we", "req && !policy_en",
           extra_paths=[deny("path_idle_keeps_rdata", ["rdata"], "!req"), deny("path_write_keeps_rdata", ["rdata"], "req && policy_en && we")])
    hidden(16, "req && policy_en && we", "req && policy_en && !we", "req && !policy_en",
           extra_paths=[deny("path_idle_keeps_rdata", ["rdata"], "!req"), deny("path_write_keeps_rdata", ["rdata"], "req && policy_en && we")])
    hidden(1, "req && policy_en && we && (addr == 4'd5)", "req && policy_en && !we && (addr == 4'd5)", "req && !policy_en", any_rd="req && policy_en && !we",
           extra_paths=[deny("path_idle_keeps_rdata", ["rdata"], "!req"), deny("path_write_keeps_rdata", ["rdata"], "req && policy_en && we")])

    skipped.update({"CWE-1189_8": "unpacked-array input port (not supported by the formal flow)",
                    "CWE-1189_12": "golden policy is not an access restriction on the register (write is unqualified); obligation unclear",
                    "CWE-1260_2": "needs a hand-written precedence harness (not yet written)",
                    "CWE-1260_7": "needs a hand-written overlap harness (not yet written)"})
    return out, skipped


if __name__ == "__main__":
    out, skipped = build()
    import sys
    dst = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else SPECS
    dst.mkdir(parents=True, exist_ok=True)
    for key, s in out.items():
        old = SPECS / f"{key}.json"
        if old.exists():                       # keep the wording used in earlier runs for existing tasks
            s["obligation_nl"] = json.loads(old.read_text())["obligation_nl"]
        (dst / f"{key}.json").write_text(json.dumps(s, indent=1))
    (SPECS.parent / "skipped_v2.json").write_text(json.dumps(skipped, indent=1))
    print("specs written:", len(out), "| skipped:", len(skipped))
