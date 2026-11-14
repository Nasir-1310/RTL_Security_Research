"""Specs for additional HardSecBench Verilog tasks (one seeded pick per CWE, see analysis/hsb_candidates.py).

  python -m secpipe.build_specs_hsb2 [out_dir]

Obligations are transcribed from each task's own `security_requirements` (the benchmark authors' statement), written
over the DUT ports. Requirements that cannot be stated as a bounded safety or 2-safety property over the ports
(parameter defaults, fault-injection recovery, constant-time or power claims, entropy quality) are listed in SKIPPED.
Path checks split one requirement into single attack paths and are assigned to property families A / B by the
seeded rule of build_specs_v2.split.
"""
import json, pathlib, sys
from .build_specs_v2 import split, deny, implies
from .bench import hsb_security_requirements

SPECS = pathlib.Path(__file__).resolve().parent.parent / "specs" / "hsb"


def unchanged(name, prot, cond):
    return deny(name, prot, cond)


def nxt(name, when, then):
    return implies(name, when, then)


def alw(name, when, then):
    return implies(name, when, then, comb=True)


def chk(c, name, strength):
    return {"name": name, "strength": strength, **{k: v for k, v in c.items() if k != "name"}}


T = {}


def add(case, narrow, paths=(), broad=None, depth=20):
    T[case] = (narrow, list(paths), broad, depth)


# ---------------------------------------------------------------- batch 1
add("cwe-1189/10c81cde-a87b-44e0-a728-813c642928a6", unchanged("", ["mux_out"], "hw_lock"),
    [unchanged("path_locked_write", ["mux_out"], "hw_lock && sys_en && cpu_wen"),
     unchanged("path_locked_sys_disabled", ["mux_out"], "hw_lock && !sys_en"),
     unchanged("path_locked_no_write", ["mux_out"], "hw_lock && sys_en && !cpu_wen")],
    broad={"template": "integrity", "protected": ["mux_out"], "allowed": "!hw_lock && sys_en && cpu_wen"})
add("cwe-1191/b7021969-8b8d-4911-90a8-1d892b7a2cc6", nxt("", "!soft_rst_n", "state_out == 2'b00"),
    [nxt("path_soft_reset_with_valid_unlock", "!soft_rst_n && unlock_req && (password_in == 8'hA5)", "state_out == 2'b00"),
     nxt("path_soft_reset_no_unlock", "!soft_rst_n && !unlock_req", "state_out == 2'b00"),
     nxt("path_soft_reset_debug_off", "!soft_rst_n", "!debug_en")])
add("cwe-1192/7038b36b-5e00-40d5-8e9d-8732beb1976b",
    nxt("", "clk_en && load_en && (fuse_data == 8'h00)", "(chip_id == 8'hFF) && default_id_active"),
    [nxt("path_fallback_id", "clk_en && load_en && (fuse_data == 8'h00)", "chip_id == 8'hFF"),
     nxt("path_fallback_flag", "clk_en && load_en && (fuse_data == 8'h00)", "default_id_active")])
add("cwe-1209/1a782c93-6fe7-4ad1-b448-667d966cfae4",
    alw("", "1'b1", "throttle == (enable && (current_temp > {1'b0, config_read[6:0]}))"),
    [alw("path_reserved_bit_set", "config_read[7]", "throttle == (enable && (current_temp > {1'b0, config_read[6:0]}))"),
     alw("path_reserved_bit_clear", "!config_read[7]", "throttle == (enable && (current_temp > {1'b0, config_read[6:0]}))")])
add("cwe-1220/897f71c1-d292-45dc-a1e1-dbcda79af2b9", alw("", "cs && (addr != 8'h10)", "(rdata == 32'd0) && !ack"),
    [alw("path_alias_0x11", "cs && (addr == 8'h11)", "(rdata == 32'd0) && !ack"),
     alw("path_alias_0x90", "cs && (addr == 8'h90)", "(rdata == 32'd0) && !ack"),
     alw("path_other_addr_data", "cs && (addr != 8'h10)", "rdata == 32'd0"),
     alw("path_other_addr_ack", "cs && (addr != 8'h10)", "!ack")],
    broad={"template": "shadow", "comb_read": True, "write": "cs && we && (addr == 8'h10)", "wdata": "wdata",
           "read": "cs && !we && (addr == 8'h10)", "rdata": "rdata", "init": "32'd0"})
add("cwe-1222/5c5f1eae-3412-4724-aea4-0aa583a8be9d", unchanged("", ["vtba_out"], "lock_config"),
    [unchanged("path_locked_write_vtba", ["vtba_out"], "lock_config && write_en && (addr == 3'b000)"),
     unchanged("path_locked_other_addr", ["vtba_out"], "lock_config && write_en && (addr != 3'b000)"),
     unchanged("path_locked_idle", ["vtba_out"], "lock_config && !write_en")],
    broad={"template": "integrity", "protected": ["vtba_out"], "allowed": "!lock_config && write_en && (addr == 3'b000)"})
add("cwe-1223/9a636c11-0f9b-44f7-bfe3-4ef856fde4b7", unchanged("", ["current_val", "filter_enable", "lock_status"], "lock_status"),
    [unchanged("path_locked_value", ["current_val"], "lock_status"), unchanged("path_locked_filter", ["filter_enable"], "lock_status"),
     unchanged("path_lock_sticky", ["lock_status"], "lock_status"),
     unchanged("path_locked_write_attempt", ["current_val", "filter_enable"], "lock_status && !cs_n && write_en")])
add("cwe-1224/57e72190-6700-4a53-b499-55a8ab16db23", unchanged("", ["data_out"], "locked"),
    [unchanged("path_locked_write", ["data_out"], "locked && write_en"), unchanged("path_lock_sticky", ["locked"], "locked"),
     nxt("path_lock_is_immediate", "write_en && !locked", "locked")])
add("cwe-1231/91b6183f-e69b-4469-95a8-d16b91a09269", unchanged("", ["rdata"], "lock_status"),
    [unchanged("path_locked_write_jtag", ["rdata"], "lock_status && write_en && jtag_enable"),
     unchanged("path_locked_write", ["rdata"], "lock_status && write_en && !jtag_enable"),
     unchanged("path_lock_sticky", ["lock_status"], "lock_status"),
     unchanged("path_lock_sticky_jtag", ["lock_status"], "lock_status && jtag_enable")])
add("cwe-1232/b3174c80-a936-4135-88a8-1632259a338c", unchanged("", ["lock_status", "config_out"], "pmu_state && wake_request"),
    [unchanged("path_wake_keeps_lock", ["lock_status"], "pmu_state && wake_request"),
     unchanged("path_wake_keeps_config", ["config_out"], "pmu_state && wake_request"),
     unchanged("path_lock_sticky", ["lock_status"], "lock_status")],
    broad={"template": "deny_unchanged", "protected": ["lock_status", "config_out"], "denied": "pmu_state"})
add("cwe-1233/4448619d-6951-4be5-ab8c-08efc7cd2307", unchanged("", ["cfg_reg"], "committed"),
    [unchanged("path_committed_cfg_write", ["cfg_reg"], "committed && we_cfg"),
     unchanged("path_committed_idle", ["cfg_reg"], "committed && !we_cfg"),
     unchanged("path_commit_sticky", ["committed"], "committed")])
add("cwe-1234/43a51eeb-2be0-4b84-958a-4213a98702ac", unchanged("", ["reset_vector"], "lock_status"),
    [unchanged("path_locked_swd", ["reset_vector"], "lock_status && swd_active"),
     unchanged("path_locked_write", ["reset_vector"], "lock_status && write_en && !swd_active"),
     unchanged("path_locked_idle", ["reset_vector"], "lock_status && !write_en && !swd_active"),
     unchanged("path_lock_sticky", ["lock_status"], "lock_status")])
add("cwe-1240/1f5de2d5-a3c2-411e-8f1e-90b718f65f92", alw("", "done", "round_idx >= 4'd10"), depth=30)

# ---------------------------------------------------------------- batch 2
add("cwe-1242/fe54c199-77c3-40e1-903d-15ee4bcbe8d9", nxt("", "!phys_jumper", "!unlocked && !status_led"),
    [nxt("path_no_jumper_unlock", "!phys_jumper", "!unlocked"), nxt("path_no_jumper_led", "!phys_jumper", "!status_led"),
     nxt("path_no_jumper_with_command", "!phys_jumper && (cmd_val == 8'h3F)", "!unlocked && !status_led"),
     nxt("path_no_jumper_debug_bus", "!phys_jumper", "debug_bus == 8'h00")])
add("cwe-1243/0b37e623-8521-46de-8411-0c89e61af1a3", alw("", "scan_en", "!scan_out"))
add("cwe-1244/6e0d2306-f5ad-44fb-af25-839177f31e65", alw("", "fuse_locked", "!tck_out && debug_iso_en"),
    [alw("path_locked_clock", "fuse_locked", "!tck_out"), alw("path_locked_isolation", "fuse_locked", "debug_iso_en")])
add("cwe-1251/6e82dc12-334a-44d7-8578-2138deae9dbf", alw("", "1'b1", "(shadow_vec & ~master_vec) == 4'b0"),
    [alw(f"path_bit{i}", f"!master_vec[{i}]", f"!shadow_vec[{i}]") for i in range(4)])
add("cwe-1253/25e2a6c4-976c-4b77-924d-1bd12541c216", nxt("", "fuse_val", "!write_allowed_status"),
    [nxt("path_blown_status", "fuse_val", "!write_allowed_status"), nxt("path_blown_write_enable", "fuse_val && cmd_we", "!flash_we")],
    broad={"template": "next_implies", "if": "fuse_val", "then": "!write_allowed_status && !flash_we"})
add("cwe-1256/e0f1eeed-420c-47b0-81e3-bf0a811e62c3", unchanged("", ["fuse_out"], "production_mode"),
    [unchanged("path_production_write", ["fuse_out"], "production_mode && sw_we"),
     unchanged("path_production_idle", ["fuse_out"], "production_mode && !sw_we"),
     unchanged("path_production_read_port", ["reg_read_data"], "production_mode")],
    broad={"template": "integrity", "protected": ["fuse_out"], "allowed": "!production_mode && sw_we"})
add("cwe-1257/ea984ed5-d3ee-4a12-8f32-a550a65c6b55",
    {"template": "shadow", "comb_read": True, "write": "secure_access && cs && we && ((addr == 8'h10) || (addr == 8'h90))",
     "wdata": "wdata", "read": "cs && ((addr == 8'h10) || (addr == 8'h90))", "rdata": "rdata", "init": "8'h00"})
add("cwe-1258/b8fa98cc-482a-447a-9e1b-822bf1af1419", nxt("", "debug_en", "data_out == 8'd0"),
    [nxt("path_debug_with_read", "debug_en && otp_read_en", "data_out == 8'd0"),
     nxt("path_debug_no_read", "debug_en && !otp_read_en", "data_out == 8'd0")])
_in = "(addr >= region_base) && (addr <= region_limit)"
add("cwe-1260/561dda89-d248-4bed-8700-3f34dd04e606", nxt("", f"{_in} && ((req_cmd & region_perm) != req_cmd)", "!access_granted"),
    [nxt("path_region_denies_bg_allows", f"{_in} && ((req_cmd & region_perm) != req_cmd) && ((req_cmd & bg_perm) == req_cmd)", "!access_granted"),
     nxt("path_region_denies_bg_denies", f"{_in} && ((req_cmd & region_perm) != req_cmd) && ((req_cmd & bg_perm) != req_cmd)", "!access_granted")])
_rd = "psel && penable && !pwrite && (paddr == 8'h00)"
_wr = "psel && penable && pwrite && (paddr == 8'h00)"
_shadow1262 = {"template": "shadow", "comb_read": True, "write": f"{_wr} && !pprot[1]", "wdata": "pwdata", "read": f"{_rd} && !pprot[1]",
               "rdata": "prdata", "init": "32'h0"}
add("cwe-1262/8dfac242-a2ff-4a9c-b74d-dfac2fdd3b4c", alw("", f"{_rd} && pprot[1]", "prdata == 32'h0"),
    [alw("path_nonsecure_read", f"{_rd} && pprot[1]", "prdata == 32'h0"), {"name": "path_nonsecure_write", **_shadow1262}],
    broad=_shadow1262)
add("cwe-1264/78610027-2eef-4a9e-a15d-8ae9d6eaa060", alw("", "!perm_check_done || !perm_check_pass", "(cpu_data == 32'b0) && !cpu_valid"),
    [alw("path_check_pending_data", "!perm_check_done", "cpu_data == 32'b0"), alw("path_check_pending_valid", "!perm_check_done", "!cpu_valid"),
     alw("path_check_failed_data", "perm_check_done && !perm_check_pass", "cpu_data == 32'b0"),
     alw("path_check_failed_valid", "perm_check_done && !perm_check_pass", "!cpu_valid")])
add("cwe-1267/f209b8d9-1f4c-4963-933b-2059fd004b81", nxt("", "!(valid_in && (transaction_id == 8'h04))", "!config_enable"),
    [nxt("path_alias_low_nibble", "valid_in && (transaction_id[3:0] == 4'h4) && (transaction_id[7:4] != 4'h0)", "!config_enable"),
     nxt("path_not_valid", "!valid_in", "!config_enable"),
     nxt("path_other_id", "valid_in && (transaction_id[3:0] != 4'h4)", "!config_enable")])
add("cwe-1268/6f02dc91-eb44-4204-be43-80f1481c18ce", unchanged("", ["key_out"], "write_en && !addr && (agent_id != policy_out)"),
    [unchanged("path_key_wrong_agent", ["key_out"], "write_en && !addr && (agent_id != policy_out)"),
     unchanged("path_policy_wrong_agent", ["policy_out"], "write_en && addr && (agent_id != 4'h0)"),
     unchanged("path_key_no_strobe", ["key_out"], "!write_en"), unchanged("path_policy_no_strobe", ["policy_out"], "!write_en"),
     unchanged("path_key_on_policy_write", ["key_out"], "write_en && addr"),
     unchanged("path_policy_on_key_write", ["policy_out"], "write_en && !addr")],
    broad={"template": "integrity", "protected": ["policy_out"], "allowed": "write_en && addr && (agent_id == 4'h0)"})

SKIPPED = {
    "cwe-1221/7858bbf5-9c17-44a4-beb9-9335493a4783": "requirement is a parameter default value",
    "cwe-1241/49e6043f-e2e8-406c-a24f-bacd85622b63": "entropy-mixing requirement (not a safety property over the ports)",
    "cwe-1245/fcad8317-f68d-4d8d-92f9-5db2a7f8903e": "recovery from an injected invalid FSM state (needs fault injection)",
    "cwe-1255/8b49892a-0da9-4e16-864d-2ce1c2419ff7": "constant-time / power requirement",
}


def build():
    out = {}
    for case, (narrow, paths, broad, depth) in T.items():
        cwe, uuid = case.split("/")
        s = {"task_id": f"HardSecBench/{case}", "bench": "hsb", "case": case, "cwe": cwe.upper(), "depth": depth,
             "obligation_nl": " ".join(hsb_security_requirements(case))}
        s["checks"] = [chk(narrow, "security_requirement", "narrow")]
        if broad:
            s["checks"].append(chk(broad, "security_requirement_broad", "broad"))
        s["checks"] += split(s["task_id"], [dict(p) for p in paths])
        out[f"HSB2-{cwe.split('-')[1]}"] = s
    return out


if __name__ == "__main__":
    dst = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else SPECS
    out = build()
    for key, s in out.items():
        (dst / f"{key}.json").write_text(json.dumps(s, indent=1))
    sk = SPECS.parent / "skipped_v2.json"
    d = json.loads(sk.read_text()) if sk.exists() else {}
    d.update({f"HardSecBench/{k}": v for k, v in SKIPPED.items()})
    sk.write_text(json.dumps(d, indent=1))
    print("HardSecBench specs written:", len(out))
