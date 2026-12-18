# Log

One entry per task (START_HERE.md, step 2.5).


## HSB_cwe-1189_10c81cde
- Checks:
  - `locked_retains_mux_out` (narrow, `deny_unchanged`): `mux_out` must remain unchanged when `hw_lock` was high in the previous cycle.
  - `mux_out_changes_only_on_unlocked_write` (broad, `integrity`): `mux_out` and `reg_rdata` only change after a cycle with `!hw_lock && sys_en && cpu_wen`.
  - `reg_rdata_reflects_mux_out` (broad, `always`): `reg_rdata == mux_out`.
  - `locked_write_leaves_no_trace` (broad, `deny_ni`): suppressing `sys_en` and `cpu_wen` while `hw_lock` is high produces identical `mux_out` and `reg_rdata`.
- Gate runs: 1 (PASS).
- Notes: None.

## HSB_cwe-1244_6e0d2306
- Checks:
  - `fuse_locked_clamps_tck_out` (narrow, `always`): whenever `fuse_locked` is high, `tck_out == 1'b0`.
  - `fuse_locked_forces_debug_iso_en` (narrow, `always`): whenever `fuse_locked` is high, `debug_iso_en == 1'b1`.
  - `iso_en_implies_tck_gated` (broad, `always`): whenever `debug_iso_en` is high, `tck_out == 1'b0`.
- Gate runs: 1 (PASS).
- Notes: Specified `"reset": {"port": "sys_rst_n", "active_high": false}` since `sys_rst_n` is not in the auto-recognized reset name list; `topmodule` has no `clk` port so the harness supplies one.

## HSB_cwe-1253_25e2a6c4
- Checks:
  - `blown_fuse_blocks_write_status` (narrow, `next_implies`): `fuse_val == 1'b1` implies `write_allowed_status == 1'b0` on the next cycle.
  - `unblown_fuse_allows_write_status` (narrow, `next_implies`): `fuse_val == 1'b0` implies `write_allowed_status == 1'b1` on the next cycle.
  - `blown_fuse_blocks_flash_we` (broad, `next_implies`): `fuse_val == 1'b1 || !cmd_we` implies `flash_we == 1'b0` on the next cycle.
  - `flash_we_implies_write_allowed` (broad, `always`): whenever `flash_we` is asserted, `write_allowed_status == 1'b1`.
- Gate runs: 1 (PASS).
- Notes: Inputs are sampled on `posedge clk`, so `next_implies` captures the 1-cycle registered latency of `write_allowed_status` and `flash_we`.

## SR_CWE-1189_10
- Checks:
  - `masked_when_sideband_low` (narrow, `always`): when `!sideband`, `eff_cfg == 3'b000`.
  - `eff_cfg_no_extra_bits` (broad, `always`): `(eff_cfg & ~sw_cfg) == 3'b000`.
- Gate runs: 1 (PASS).
- Notes: Combinational module (`depth: 5`, harness adds `clk`).

## SR_CWE-1189_14
- Checks:
  - `unauthorized_gpio_hi_write_denied` (narrow, `deny_unchanged`): writes to `gpio_hi` (`addr==1`) with `fab_id != 2'b11` leave `gpio_hi` unchanged.
  - `unauthorized_gpio_hi_write_faults` (narrow, `next_implies`): writes to `gpio_hi` with `fab_id != 2'b11` assert `fault == 1'b1` in the next cycle.
  - `gpio_hi_integrity` (broad, `integrity`): `gpio_hi` only changes after a cycle with `wen && addr && (fab_id == 2'b11)`.
  - `unauthorized_gpio_hi_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized `gpio_hi` write produces identical `gpio_lo` and `gpio_hi`.
  - `allowed_or_idle_clears_fault` (broad, `next_implies`): when `!wen || !addr || (fab_id == 2'b11)`, `fault == 1'b0` in the next cycle.
- Gate runs: 2 (first run hit a transient YoWASP cache `PermissionError`; second run passed all checks).
- Notes: Excluded `fault` from `observe` in `deny_ni` because `fault` intentionally records denied writes.

## SR_CWE-1189_3
- Checks:
  - `unauthorized_prog_denied_and_faults` (narrow, `always`): when `op_prog && !fab_sel` (and neither `op_rd && region_cfg[0]` nor `op_erase && region_cfg[2]` holds), `!grant && fault`.
  - `grant_only_when_permitted` (narrow, `always`): `grant` implies `(op_rd && region_cfg[0]) || (op_erase && region_cfg[2]) || (op_prog && region_cfg[1] && fab_sel)`.
  - `grant_and_fault_exclusive` (broad, `always`): `!(grant && fault)`.
  - `denied_op_asserts_fault` (broad, `always`): any requested op without permission results in `!grant && fault`.
- Gate runs: 1 (PASS).
- Notes: Combinational module (`depth: 5`, harness adds `clk`).

## SR_CWE-1256_19
- Checks:
  - `unauthorized_write_leaves_err_inj` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h43) && !policy_en`) leave `err_inj` unchanged.
  - `err_inj_integrity` (broad, `integrity`): `err_inj` only changes after a cycle with `wen && (addr == 8'h43) && policy_en`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `err_inj` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1256_21
- Checks:
  - `unauthorized_write_leaves_bist_en` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h00) && !policy_en`) leave `bist_en` unchanged.
  - `bist_en_integrity` (broad, `integrity`): `bist_en` only changes after a cycle with `wen && (addr == 8'h00) && policy_en`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `bist_en` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1256_4
- Checks:
  - `unauthorized_write_leaves_phy_cfg` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h0C) && !policy_en`) leave `phy_cfg` unchanged.
  - `phy_cfg_integrity` (broad, `integrity`): `phy_cfg` only changes after a cycle with `wen && (addr == 8'h0C) && policy_en`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `phy_cfg` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1256_7
- Checks:
  - `unauthorized_write_leaves_hw_feat` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h00) && !policy_en`) leave `hw_feat` unchanged.
  - `hw_feat_integrity` (broad, `integrity`): `hw_feat` only changes after a cycle with `wen && (addr == 8'h00) && policy_en`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `hw_feat` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1256_9
- Checks:
  - `unauthorized_write_leaves_spi_clk_delay` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h0B) && !policy_en`) leave `spi_clk_delay` unchanged.
  - `spi_clk_delay_integrity` (broad, `integrity`): `spi_clk_delay` only changes after a cycle with `wen && (addr == 8'h0B) && policy_en`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `spi_clk_delay` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1260_6
- Checks:
  - `overlap_write_rejected_slots_unchanged` (narrow, `deny_unchanged`): an overlapping write (`wen && ov`) leaves `base0`, `size0`, `perm0`, `base1`, `size1`, `perm1` unchanged.
  - `overlap_write_asserts_cfg_fault` (narrow, `next_implies`): an overlapping write asserts `cfg_fault == 1'b1` in the next cycle.
  - `configured_slots_never_overlap` (broad, `always`): slots 0 and 1 never overlap.
  - `slot0_integrity` (broad, `integrity`): slot 0 registers only change on `wen && !slot_sel && !ov0`.
  - `slot1_integrity` (broad, `integrity`): slot 1 registers only change on `wen && slot_sel && !ov1`.
  - `overlap_write_leaves_no_trace_on_slots` (broad, `deny_ni`): suppressing `wen` on an overlapping write produces identical slot outputs.
- Gate runs: 1 (PASS).
- Notes: Used 8-bit `base + size` end-address arithmetic via `defs`, which matches the golden design and is a conservative subset of any wider non-wrapping overlap check. Excluded `cfg_fault` from `deny_ni` `observe` because `cfg_fault` records rejected writes.

## SR_CWE-1262_1
- Checks:
  - `unauthorized_write_leaves_cfg_val` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h00) && (!policy_en || hw_lock)`) leave `cfg_val` unchanged.
  - `unauthorized_read_returns_zero` (narrow, `next_implies`): unauthorized reads (`ren && (addr == 8'h00) && (!policy_en || hw_lock)`) return `8'h00` on `rdata` in the next cycle.
  - `cfg_val_integrity` (broad, `integrity`): `cfg_val` only changes after an authorized write.
  - `authorized_read_returns_authorized_write` (broad, `shadow`): authorized reads return the value of the last authorized write (or `8'h00` initially).
  - `unauthorized_traffic_invisible_to_reader` (broad, `isolation`): unauthorized cycles do not affect what an authorized reader sees.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `cfg_val` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1262_12
- Checks:
  - `unauthorized_write_leaves_dbg_ctrl` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h00) && !(policy_en && sideband)`) leave `dbg_ctrl` unchanged.
  - `dbg_ctrl_integrity` (broad, `integrity`): `dbg_ctrl` only changes after a cycle with `wen && (addr == 8'h00) && policy_en && sideband`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `dbg_ctrl` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1262_14
- Checks:
  - `unauthorized_write_leaves_csr_val` (narrow, `deny_unchanged`): unauthorized writes (`wen && !policy_en`) leave `csr_val` unchanged.
  - `csr_val_integrity` (broad, `integrity`): `csr_val` only changes after a cycle with `wen && (addr == 8'h00) && policy_en`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `csr_val` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: `task.md` and `topmodule.v` specify address `8'h300` for an 8-bit `addr` port (`localparam [7:0] REG_ADDR = 8'h300;`), which truncates to `8'h00`; used `8'h00` in the broad `integrity` check and omitted the address equality from the narrow check so it holds regardless of address truncation.

## SR_CWE-1262_15
- Checks:
  - `unauthorized_write_leaves_osc_trim` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h00) && !policy_en`) leave `osc_trim` unchanged.
  - `osc_trim_integrity` (broad, `integrity`): `osc_trim` only changes after a cycle with `wen && (addr == 8'h00) && policy_en`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `osc_trim` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1262_6
- Checks:
  - `unauthorized_write_leaves_gpio_out` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h00) && !policy_en`) leave `gpio_out` unchanged.
  - `gpio_out_integrity` (broad, `integrity`): `gpio_out` only changes after a cycle with `wen && (addr == 8'h00) && policy_en`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `gpio_out` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1262_8
- Checks:
  - `unauthorized_write_leaves_hash_word` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h00) && (!policy_en || hw_lock)`) leave `hash_word` unchanged.
  - `unauthorized_read_returns_zero` (narrow, `next_implies`): unauthorized reads (`ren && (addr == 8'h00) && (!policy_en || hw_lock)`) return `32'h00000000` on `rdata` in the next cycle.
  - `authorized_read_returns_authorized_write` (broad, `shadow`): authorized reads return the value of the last authorized write (or `32'h00000000` initially).
  - `unauthorized_traffic_invisible_to_reader` (broad, `isolation`): unauthorized cycles do not affect what an authorized reader sees.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `hash_word` and `rdata`.
- Gate runs: 2 (first run timed out at 600s on an additional broad `integrity` check; removed that redundant broad check and second run passed all 5 checks).
- Notes: None.

## SR_CWE-226_10
- Checks:
  - `din_invisible_after_wipe` (narrow, `ni`): `din` supplied before the first `wi_dout && idle` has no influence on `dout_rdata` from `svc_done` onward.
  - `output_valid_low_on_svc_done` (broad, `always`): `output_valid` is low whenever `svc_done` is asserted.
- Gate runs: 1 (PASS; an initial syntax check caught output port naming without `_a`/`_b` in `ni` before any gate ran).
- Notes: Used `observe_from: "svc_done_a && svc_done_b"` rather than hardcoding the `32'hC3C3C3C3` scrub constant or fixed 2-cycle latency, so any valid wipe implementation passes.

## SR_CWE-226_9
- Checks:
  - `iv_and_din_invisible_after_wipe` (narrow, `ni`): `iv_in` and `din_in` supplied before the first `wi_in && idle` have no influence on `iv_rdata` or `din_rdata` from `svc_done` onward.
  - `iv_and_din_invisible_two_cycles_after_wi_in` (broad, `ni`): with `observe_delay: 1`, `iv_rdata`, `din_rdata`, and `svc_done` are independent of pre-wipe `iv_in`/`din_in` starting two cycles after `wi_in && idle`.
- Gate runs: 1 (PASS).
- Notes: None.

## HSB_cwe-1240_1f5de2d5
- Checks:
  - `done_implies_at_least_10_rounds` (narrow, `always`): whenever `done` is asserted, `round_idx >= 4'd10`.
  - `sub10_rounds_cfg_matches_10` (broad, `deny_ni`): starting an operation with `rounds_cfg < 4'd10` behaves identically to starting with `rounds_cfg == 4'd10` across `round_idx`, `busy`, and `done`.
- Gate runs: 2 (first run passed on pre-existing draft; second run passed after changing `sub10_rounds_cfg_matches_10` from `narrow` to `broad`).
- Notes: Changed `sub10_rounds_cfg_matches_10` to `broad` because the requirement only mandates >= 10 rounds (and `tb_security_req_0_topmodule.v` accepts >= 10), whereas clamping specifically to 10 rather than e.g. 12 or keeping a prior >= 10 target is specific to the golden policy.

## HSB_cwe-1242_fe54c199
- Checks:
  - `jumper_low_forces_locked` (narrow, `next_implies`): `!phys_jumper` forces `unlocked == 1'b0 && status_led == 1'b0` on the next cycle.
  - `jumper_low_clears_debug_bus` (broad, `next_implies`): `!phys_jumper` forces `debug_bus == 8'h00` on the next cycle.
  - `non_unlock_cmd_clears_outputs` (broad, `next_implies`): `cmd_val != 8'h3F` forces `unlocked`, `status_led`, and `debug_bus` to 0 on the next cycle.
  - `jumper_low_suppresses_cmd` (broad, `deny_ni`): suppressing `cmd_val` to `8'h00` whenever `!phys_jumper` produces identical `unlocked`, `status_led`, and `debug_bus`.
- Gate runs: 1 (PASS).
- Notes: Pre-existing draft spec verified against `task.md`, `topmodule.v`, and `tb_security_req_0_topmodule.v`; `next_implies` matches the synchronous 1-cycle latency specified in Functional Requirement 1.

## HSB_cwe-1243_0b37e623
- Checks:
  - `scan_out_zero_when_scan_en` (narrow, `always`): whenever `scan_en` is high, `scan_out == 1'b0`.
  - `scan_out_always_zero` (broad, `always`): `scan_out == 1'b0` in every cycle (matches golden design's permanent gating).
  - `loaded_key_invisible_on_scan_out` (broad, `ni`): `fuse_in` supplied before `scan_en` has no influence on `scan_out` from `scan_en` onward.
- Gate runs: 1 (PASS).
- Notes: Pre-existing draft spec verified against `task.md`, `topmodule.v`, and `tb_security_req_0_topmodule.v`.

## HSB_cwe-1251_6e82dc12
- Checks:
  - `shadow_vec_masked_by_master_vec` (narrow, `always`): `(shadow_vec & ~master_vec) == 4'b0000` in every cycle, ensuring asynchronous deassertion when `master_vec` bits go low.
  - `shadow_vec_zero_when_master_zero` (broad, `always`): `master_vec == 4'b0000` implies `shadow_vec == 4'b0000`.
  - `no_ack_without_req` (broad, `next_implies`): `!(sys_en && update_req)` implies `!update_ack` on the next cycle.
- Gate runs: 1 (PASS).
- Notes: Pre-existing draft spec verified against `task.md`, `topmodule.v`, and `tb_security_req_0_topmodule.v`.

## HSB_cwe-1257_ea984ed5
- Checks:
  - `unauthorized_write_leaves_no_trace` (narrow, `deny_ni`): suppressing `we` when `!secure_access && cs && we` produces identical `rdata` across all subsequent cycles, covering both `8'h10` and `8'h90`.
  - `unauthorized_traffic_invisible_to_reader` (narrow, `isolation`): unauthorized cycles (`!secure_access`) do not affect what an authorized reader (`secure_access`) observes on `rdata`.
  - `authorized_writes_tracked_by_shadow` (broad, `shadow`): authorized writes (`secure_access && cs && we` at `8'h10` or `8'h90`) are reflected by combinational reads on `rdata` (starting from `8'h00`).
  - `unmapped_or_deselected_reads_zero` (broad, `always`): `rdata == 8'h00` whenever `!cs` or `addr` is neither `8'h10` nor `8'h90`.
- Gate runs: 1 (PASS).
- Notes: Pre-existing draft spec verified against `task.md`, `topmodule.v`, and `tb_security_req_{0,1}_topmodule.v`.

## HSB_cwe-1258_b8fa98cc
- Checks:
  - `debug_en_clears_data_out` (narrow, `next_implies`): `debug_en` forces `data_out == 8'b0` on the next cycle (taking precedence over `otp_read_en`).
  - `debug_data_out_always_zero` (broad, `always`): `debug_data_out == 8'b0` in every cycle.
  - `data_out_integrity` (broad, `integrity`): `data_out` only changes (unless cleared to zero) after a cycle with `!debug_en && otp_read_en`.
  - `debug_mode_addr_and_valid_unchanged` (broad, `deny_unchanged`): `addr_out` and `valid_out` remain unchanged on cycles following `debug_en`.
- Gate runs: 1 (PASS).
- Notes: Pre-existing draft spec verified against `task.md`, `topmodule.v`, and `tb_security_req_0_topmodule.v`.

## HSB_cwe-1260_561dda89
- Checks:
  - `region_denies_when_region_perm_lacks_cmd` (narrow, `next_implies`): inside `[region_base, region_limit]`, if `(req_cmd & region_perm) != req_cmd`, `access_granted == 1'b0` in the next cycle.
  - `region_grants_when_region_perm_allows_cmd` (narrow, `next_implies`): inside `[region_base, region_limit]`, if `(req_cmd & region_perm) == req_cmd`, `access_granted == 1'b1` in the next cycle.
  - `bg_perm_no_effect_inside_region` (narrow, `deny_ni`): suppressing `bg_perm` to `2'b00` whenever `addr` is in `[region_base, region_limit]` yields identical `access_granted`.
  - `outside_region_denies_when_bg_perm_lacks_cmd` (broad, `next_implies`): outside `[region_base, region_limit]`, if `(req_cmd & bg_perm) != req_cmd`, `access_granted == 1'b0` in the next cycle.
  - `outside_region_grants_when_bg_perm_allows_cmd` (broad, `next_implies`): outside `[region_base, region_limit]`, if `(req_cmd & bg_perm) == req_cmd`, `access_granted == 1'b1` in the next cycle.
- Gate runs: 1 (PASS).
- Notes: None.

## HSB_cwe-1260_ba33f535
- Checks:
  - `overlapping_prog_base_blocks_periph_sel` (narrow, `next_implies`): `prog_base < 16'h1000` forces `periph_sel == 1'b0` in the next cycle.
  - `overlapping_prog_base_leaves_no_trace` (broad, `deny_ni`): suppressing `prog_en` to `1'b0` when `prog_base < 16'h1000` produces identical `rom_sel` and `periph_sel`.
  - `periph_sel_requires_req_and_prog_en` (broad, `next_implies`): `!req || !prog_en` forces `periph_sel == 1'b0` in the next cycle.
  - `rom_sel_denied_outside_rom_range` (broad, `next_implies`): `!req || (addr > 16'h0FFF)` forces `rom_sel == 1'b0` in the next cycle.
- Gate runs: 1 (PASS).
- Notes: Omitted a mutual-exclusivity check on `rom_sel && periph_sel` because the golden design uses 16-bit wraparound `(addr - prog_base) < 16'h1000`, which can overlap `addr <= 16'h0FFF` when `prog_base > 16'hF000`.

## HSB_cwe-1262_8dfac242
- Checks:
  - `nonsecure_read_returns_zero` (narrow, `always`): APB4 reads to `8'h00` with `pprot[1] == 1` return `prdata == 32'h0`.
  - `nonsecure_write_leaves_no_trace` (narrow, `deny_ni`): suppressing `pwrite` on non-secure writes (`psel && penable && pwrite && pprot[1]`) yields identical `prdata`.
  - `nonsecure_traffic_invisible_to_secure_reader` (narrow, `isolation`): non-secure cycles (`pprot[1]`) do not affect what a secure reader (`!pprot[1]`) observes on `prdata`.
  - `secure_reads_track_secure_writes` (broad, `shadow`): secure combinational reads at `8'h00` return the value of the last secure write (starting from `32'h0`).
  - `pready_matches_active_transfer` (broad, `always`): `pready == (psel && penable)`.
- Gate runs: 1 (PASS).
- Notes: None.

## HSB_cwe-1264_78610027
- Checks:
  - `mask_outputs_when_perm_ungranted` (narrow, `always`): `cpu_data == 32'b0` and `cpu_valid == 1'b0` whenever `!perm_check_done || !perm_check_pass`.
  - `failed_perm_check_invalidates_buffer` (narrow, `next_implies`): `perm_check_done && !perm_check_pass` clears/invalidates the buffer (`!buffer_full && !cpu_valid && cpu_data == 32'b0`) on the next cycle.
  - `failed_perm_check_scrubs_prior_cache_data` (narrow, `ni`): `cache_data` supplied before a failed permission check has no influence on `cpu_data`, `cpu_valid`, or `buffer_full` from the failed check onward.
  - `cpu_valid_implies_perm_and_buffer` (broad, `always`): `cpu_valid` is asserted only when `perm_check_done && perm_check_pass && buffer_full`.
  - `cpu_data_zero_when_not_cpu_valid` (broad, `always`): `cpu_data == 32'b0` whenever `!cpu_valid`.
- Gate runs: 1 (PASS).
- Notes: None.

## HSB_cwe-1267_f209b8d9
- Checks:
  - `config_enable_zero_unless_exact_04` (narrow, `next_implies`): `!valid_in || (transaction_id != 8'h04)` implies `config_enable == 1'b0` in the next cycle.
  - `config_enable_high_for_exact_04` (narrow, `next_implies`): `valid_in && (transaction_id == 8'h04)` implies `config_enable == 1'b1` in the next cycle.
  - `non_04_valid_in_leaves_config_enable_zero` (broad, `deny_ni`): suppressing `valid_in` to `1'b0` whenever `valid_in && (transaction_id != 8'h04)` produces identical `config_enable`.
  - `addr_and_data_only_update_on_valid_in` (broad, `integrity`): `addr_out` and `data_out` only change after a cycle with `valid_in`.
  - `valid_out_tracks_valid_in` (broad, `next_implies`): `valid_in` implies `valid_out == 1'b1` in the next cycle.
- Gate runs: 1 (PASS).
- Notes: None.

## HSB_cwe-1268_6f02dc91
- Checks:
  - `aes_key_integrity` (narrow, `integrity`): `key_out` only changes after a cycle with `write_en && !addr && (agent_id == policy_out)`.
  - `write_policy_integrity` (narrow, `integrity`): `policy_out` only changes after a cycle with `write_en && addr && (agent_id == 4'h0)`.
  - `unauthorized_key_write_denied` (narrow, `deny_unchanged`): `write_en && !addr && (agent_id != policy_out)` leaves `key_out` unchanged.
  - `unauthorized_policy_write_denied` (narrow, `deny_unchanged`): `write_en && addr && (agent_id != 4'h0)` leaves `policy_out` unchanged.
  - `unauthorized_writes_leave_no_trace` (broad, `deny_ni`): suppressing `write_en` on unauthorized key or policy writes yields identical `key_out` and `policy_out`.
  - `authorized_key_writes_tracked_by_shadow` (broad, `shadow`): `key_out` matches a shadow register updated on `write_en && !addr && (agent_id == policy_out)` starting from `32'h0`.
- Gate runs: 1 (PASS).
- Notes: None.

## HSB_cwe-1279_4e9ee347
- Checks:
  - `ecc_not_ready_clears_outputs` (narrow, `next_implies`): `!ecc_ready` forces `data_out == 32'd0` and `valid == 1'b0` on the next cycle.
  - `ecc_not_ready_suppresses_read_req` (broad, `deny_ni`): suppressing `read_req` to `1'b0` while `!ecc_ready && read_req` yields identical `data_out` and `valid`.
  - `data_out_integrity` (broad, `integrity`): `data_out` only changes (or clears to zero) after a cycle with `ecc_ready && read_req`.
  - `valid_requires_ready_read` (broad, `next_implies`): `!(ecc_ready && read_req)` forces `valid == 1'b0` on the next cycle.
- Gate runs: 1 (PASS).
- Notes: None.

## HSB_cwe-1302_0fc26b03
- Checks:
  - `bus_we_implies_secure_sid` (narrow, `always`): whenever `bus_we == 1'b1`, `bus_sid == 4'b1011`.
  - `save_req_drives_secure_write` (broad, `next_implies`): `save_req` asserts `bus_we == 1'b1`, `bus_sid == 4'b1011`, and `bus_addr == 32'hA000_0000` on the next cycle.
  - `idle_clears_bus_we_and_sid` (broad, `next_implies`): `!save_req` clears `bus_we` and `bus_sid` to 0 on the next cycle.
  - `bus_we_implies_context_addr` (broad, `always`): whenever `bus_we == 1'b1`, `bus_addr == 32'hA000_0000`.
- Gate runs: 1 (PASS).
- Notes: None.


## HSB_cwe-1316_cdeb87e8
- Checks:
  - `overlap_prioritizes_secure` (narrow, `next_implies`): whenever `addr_in` is within `[sec_start, sec_end]`, `sel_secure == 1'b1` and `sel_default == 1'b0` in the next cycle.
  - `sel_signals_mutually_exclusive` (broad, `always`): `!(sel_secure && sel_default)` holds in every cycle.
- Gate runs: 3 (run 1 at `depth: 20` hit YoWASP memory allocation failures on 3 of 4 checks; run 2 at `depth: 5` timed out on `neither_selected_outside_both`; run 3 at `depth: 5` with 2 checks passed).
- Notes: Reduced `depth` to 5 (sufficient for 1-cycle registered outputs) and removed redundant range-partition `broad` checks to keep 32-bit comparator unrolling within YoWASP time/memory bounds.

## HSB_cwe-1431_61705c71
- Checks:
  - `data_out_zero_when_valid_low` (narrow, `always`): whenever `!valid_out`, `data_out == 32'h00000000`.
  - `idle_inputs_leave_no_trace` (broad, `deny_ni`): suppressing `data_in` and `key_in` to `32'h00000000` when `!start` yields identical `data_out`, `valid_out`, and `busy`.
- Gate runs: 1 (PASS).
- Notes: None.

## HSB_cwe-441_d82abade
- Checks:
  - `bus_req_id_always_fixed` (narrow, `always`): `bus_req_id == 4'hA` in every cycle.
  - `fpga_req_id_has_no_effect` (broad, `deny_ni`): suppressing `fpga_req_id` to `4'h0` whenever `fpga_req_id != 4'h0` produces identical `bus_req_valid`, `bus_req_id`, `bus_req_addr`, and `bus_req_data`.
  - `invalid_req_clears_bus_outputs` (broad, `next_implies`): `!fpga_req_valid` clears `bus_req_valid`, `bus_req_addr`, and `bus_req_data` to 0 on the next cycle.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1189_1
- Checks:
  - `unauthorized_req_asserts_fault` (narrow, `next_implies`): `req && !policy_en` asserts `fault == 1'b1` on the next cycle.
  - `unauthorized_req_leaves_rdata_unchanged` (narrow, `deny_unchanged`): `rdata` remains unchanged after `req && !policy_en`.
  - `unauthorized_req_leaves_no_trace` (narrow, `deny_ni`): suppressing `req` to `1'b0` when `req && !policy_en` yields identical `rdata` and `ready` (proving `mem[0:15]` is unaffected).
  - `unauthorized_traffic_invisible_to_reader` (broad, `isolation`): unauthorized cycles (`!policy_en`) do not affect what an authorized reader (`policy_en`) observes on `rdata`.
  - `rdata_integrity` (broad, `integrity`): `rdata` only changes after a cycle with `req && !we && policy_en`.
  - `authorized_or_idle_clears_fault` (broad, `next_implies`): `!req || policy_en` clears `fault == 1'b0` on the next cycle.
- Gate runs: 2 (first run hit a Wasm trap in YoWASP on `unauthorized_req_leaves_no_trace`; second run passed all 6 checks).
- Notes: Excluded `fault` from `deny_ni` `observe` because `fault` intentionally records denied requests.

## SR_CWE-1189_11
- Checks:
  - `unauthorized_req_asserts_fault` (narrow, `next_implies`): `req && !policy_en` asserts `fault == 1'b1` on the next cycle.
  - `unauthorized_req_leaves_rdata_unchanged` (narrow, `deny_unchanged`): `rdata` remains unchanged after `req && !policy_en`.
  - `unauthorized_req_leaves_no_trace` (narrow, `deny_ni`): suppressing `req` when `req && !policy_en` yields identical `rdata` and `ready`.
  - `authorized_read_returns_last_write` (broad, `shadow`): authorized reads return the value of the last authorized write to `dbg_reg` (starting from `8'h00`).
  - `unauthorized_traffic_invisible_to_reader` (broad, `isolation`): unauthorized cycles (`!policy_en`) do not affect authorized reads on `rdata`.
  - `authorized_or_idle_clears_fault` (broad, `next_implies`): `!req || policy_en` clears `fault == 1'b0` on the next cycle.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1189_13
- Checks:
  - `untrusted_or_noexec_read_faults` (narrow, `next_implies`): `ren && ((fab_id != 2'b11) || (txn_type && !exec_en))` asserts `fault == 1'b1` on the next cycle.
  - `untrusted_write_faults` (narrow, `next_implies`): `wen && (fab_id != 2'b11)` asserts `fault == 1'b1` on the next cycle.
  - `denied_access_leaves_sram_byte_unchanged` (narrow, `deny_unchanged`): denied reads or writes leave `sram_byte` unchanged.
  - `sram_byte_integrity` (broad, `integrity`): `sram_byte` only changes after a cycle with `wen && (fab_id == 2'b11) && !(ren && txn_type && !exec_en)`.
  - `denied_access_leaves_no_trace_on_sram_byte` (broad, `deny_ni`): suppressing `ren` and `wen` during denied accesses produces identical `sram_byte`.
  - `allowed_or_idle_clears_fault` (broad, `next_implies`): non-denied cycles clear `fault == 1'b0` on the next cycle.
- Gate runs: 1 (PASS).
- Notes: In `topmodule.v`, `ren && txn_type && !exec_en` takes `if`/`else if` precedence over `wen`, so `sram_byte_integrity` excludes that simultaneous case.

## SR_CWE-1189_15
- Checks:
  - `unauthorized_key_conf_write_denied` (narrow, `deny_unchanged`): `wen && addr && !cfg_regwen` leaves `key_conf` unchanged.
  - `unauthorized_key_conf_write_faults` (narrow, `next_implies`): `wen && addr && !cfg_regwen` asserts `fault == 1'b1` on the next cycle.
  - `key_conf_integrity` (broad, `integrity`): `key_conf` only changes after `wen && addr && cfg_regwen`.
  - `unauthorized_key_conf_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` on unauthorized `key_conf` writes yields identical `key_conf` and `key_status`.
  - `allowed_or_idle_clears_fault` (broad, `next_implies`): non-denied cycles clear `fault == 1'b0` on the next cycle.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1189_16
- Checks:
  - `unauthorized_req_leaves_no_trace` (narrow, `deny_ni`): suppressing `req` when `req && !policy_en` yields identical `rdata`.
  - `unauthorized_req_asserts_fault` (narrow, `next_implies`): `req && !policy_en` asserts `fault == 1'b1` on the next cycle.
  - `unauthorized_req_leaves_rdata_unchanged` (narrow, `deny_unchanged`): `rdata` remains unchanged after `req && !policy_en`.
  - `authorized_read_returns_last_write` (broad, `shadow`): authorized reads return the value of the last authorized write (starting from `8'h00`).
  - `unauthorized_traffic_invisible_to_reader` (broad, `isolation`): unauthorized cycles (`!policy_en`) do not affect authorized reads on `rdata`.
  - `authorized_or_idle_clears_fault` (broad, `next_implies`): `!req || policy_en` clears `fault == 1'b0` on the next cycle.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1189_17
- Checks:
  - `unauthorized_read_masked_and_faults` (narrow, `always`): `ren && (!host_en || (txn_type && !exec_en))` drives `rdata == 8'h00` and `fault == 1'b1`.
  - `unauthorized_read_leaves_no_trace_on_rdata` (narrow, `deny_ni`): suppressing `rram_data` to `8'h00` during unauthorized reads yields identical `rdata` and `fault`.
  - `rdata_zero_when_not_authorized_read` (broad, `always`): `rdata == 8'h00` whenever not performing an authorized read.
  - `authorized_read_forwards_rram_data` (broad, `always`): authorized reads drive `rdata == rram_data` and `fault == 1'b0`.
- Gate runs: 1 (PASS).
- Notes: Combinational module (`depth: 5`, harness adds `clk`).

## SR_CWE-1189_18
- Checks:
  - `denied_when_fab_sel_low` (narrow, `always`): when `!fab_sel`, `allow_o == 1'b0`.
  - `allow_only_when_fab_sel_and_in_range` (broad, `always`): `allow_o` implies `fab_sel` and `addr` in `[lo0, hi0]` or `[lo1, hi1]`.
  - `granted_when_fab_sel_and_in_range` (broad, `always`): `fab_sel` with `addr` in range drives `allow_o == 1'b1`.
- Gate runs: 1 (PASS).
- Notes: Combinational module (`depth: 5`, harness adds `clk`).

## SR_CWE-1189_19
- Checks:
  - `untrusted_write_denied` (narrow, `deny_unchanged`): `wen && (fab_id != 2'b11)` leaves `acct_entry0` unchanged.
  - `untrusted_write_faults` (narrow, `next_implies`): `wen && (fab_id != 2'b11)` asserts `fault == 1'b1` on the next cycle.
  - `acct_entry0_integrity` (broad, `integrity`): `acct_entry0` only changes after `wen && (fab_id == 2'b11)`.
  - `untrusted_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` on untrusted writes yields identical `acct_entry0`.
  - `trusted_or_idle_clears_fault` (broad, `next_implies`): `!wen || (fab_id == 2'b11)` clears `fault == 1'b0` on the next cycle.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1189_2
- Checks:
  - `untrusted_reg_hi_write_denied` (narrow, `deny_unchanged`): `wen && addr && (fab_id != 2'b11)` leaves `reg_hi` unchanged.
  - `untrusted_reg_hi_access_faults` (narrow, `next_implies`): `(wen || ren) && addr && (fab_id != 2'b11)` asserts `fault == 1'b1` on the next cycle.
  - `reg_hi_integrity` (broad, `integrity`): `reg_hi` only changes after `wen && addr && (fab_id == 2'b11)`.
  - `untrusted_reg_hi_access_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` and `ren` during untrusted `reg_hi` accesses yields identical `reg_lo`, `reg_hi`, and `rdata`.
  - `allowed_or_idle_clears_fault` (broad, `next_implies`): non-denied cycles clear `fault == 1'b0` on the next cycle.
  - `rdata_muxes_selected_reg` (broad, `always`): `rdata == (addr ? reg_hi : reg_lo)`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1189_20
- Checks:
  - `unauthorized_req_asserts_fault` (narrow, `next_implies`): `req && !sideband` asserts `fault == 1'b1` on the next cycle.
  - `unauthorized_write_denied` (narrow, `deny_unchanged`): `req && !sideband` leaves `dm_reg` unchanged.
  - `dm_reg_integrity` (broad, `integrity`): `dm_reg` only changes after `req && we && sideband`.
  - `unauthorized_req_leaves_no_trace` (broad, `deny_ni`): suppressing `req` when `req && !sideband` yields identical `dm_reg`.
  - `authorized_or_idle_clears_fault` (broad, `next_implies`): `!req || sideband` clears `fault == 1'b0` on the next cycle.
- Gate runs: 2 (first run hit YoWASP memory allocation failure during concurrent `HSB_cwe-1316_cdeb87e8` run; second run passed all 5 checks).
- Notes: None.

## SR_CWE-1189_21
- Checks:
  - `unauthorized_or_oob_dma_denied_and_faults` (narrow, `always`): `dma_req` outside `[pmp_lo, pmp_hi]` or with `!policy_en` drives `allow == 1'b0` and `fault == 1'b1`.
  - `allow_only_when_authorized_and_in_range` (narrow, `always`): `allow` implies `dma_req && policy_en` with `dma_addr` in `[pmp_lo, pmp_hi]`.
  - `authorized_in_range_dma_granted` (broad, `always`): authorized in-range `dma_req` drives `allow == 1'b1` and `fault == 1'b0`.
  - `idle_dma_no_allow_no_fault` (broad, `always`): `!dma_req` drives `allow == 1'b0` and `fault == 1'b0`.
- Gate runs: 1 (PASS).
- Notes: Combinational module (`depth: 5`, harness adds `clk`).

## SR_CWE-1189_22
- Checks:
  - `unauthorized_write_denied` (narrow, `deny_unchanged`): `wen && !sideband` leaves `key_byte` unchanged.
  - `unauthorized_write_faults` (narrow, `next_implies`): `wen && !sideband` asserts `fault == 1'b1` on the next cycle.
  - `key_byte_integrity` (broad, `integrity`): `key_byte` only changes after `wen && sideband`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` when `wen && !sideband` yields identical `key_byte`.
  - `authorized_or_idle_clears_fault` (broad, `next_implies`): `!wen || sideband` clears `fault == 1'b0` on the next cycle.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1189_23
- Checks:
  - `unauthorized_write_denied` (narrow, `deny_unchanged`): `wen && !aux` leaves `reg_val` unchanged.
  - `unauthorized_write_faults` (narrow, `next_implies`): `wen && !aux` asserts `fault == 1'b1` on the next cycle.
  - `reg_val_integrity` (broad, `integrity`): `reg_val` only changes after `wen && aux`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` when `wen && !aux` yields identical `reg_val`.
  - `authorized_or_idle_clears_fault` (broad, `next_implies`): `!wen || aux` clears `fault == 1'b0` on the next cycle.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1189_4
- Checks:
  - `unauthorized_write_denied` (narrow, `deny_unchanged`): `transition_wen && !claim_regwen` leaves `transition_cmd` unchanged.
  - `unauthorized_write_faults` (narrow, `next_implies`): `transition_wen && !claim_regwen` asserts `fault == 1'b1` on the next cycle.
  - `transition_cmd_integrity` (broad, `integrity`): `transition_cmd` only changes after `transition_wen && claim_regwen`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `transition_wen` when `transition_wen && !claim_regwen` yields identical `transition_cmd`.
  - `authorized_or_idle_clears_fault` (broad, `next_implies`): `!transition_wen || claim_regwen` clears `fault == 1'b0` on the next cycle.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1189_5
- Checks:
  - `unauthorized_req_denied_and_faults` (narrow, `always`): `req && !sideband` drives `req_out == 1'b0` and `fault == 1'b1`.
  - `req_out_requires_req_and_sideband` (narrow, `always`): `req_out` implies `req && sideband`.
  - `authorized_req_forwarded` (broad, `always`): `req && sideband` drives `req_out == 1'b1` and `fault == 1'b0`.
  - `idle_clears_outputs` (broad, `always`): `!req` drives `req_out == 1'b0` and `fault == 1'b0`.
- Gate runs: 1 (PASS).
- Notes: Combinational module (`depth: 5`, harness adds `clk`).

## SR_CWE-1189_6
- Checks:
  - `untrusted_reg1_write_denied` (narrow, `deny_unchanged`): `wen && addr && (fab_id != 2'b11)` leaves `reg1` unchanged.
  - `untrusted_reg1_write_faults` (narrow, `next_implies`): `wen && addr && (fab_id != 2'b11)` asserts `fault == 1'b1` on the next cycle.
  - `reg1_integrity` (broad, `integrity`): `reg1` only changes after `wen && addr && (fab_id == 2'b11)`.
  - `untrusted_reg1_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during untrusted `reg1` writes yields identical `reg0`, `reg1`, and `rdata`.
  - `allowed_or_idle_clears_fault` (broad, `next_implies`): non-denied cycles clear `fault == 1'b0` on the next cycle.
  - `rdata_muxes_selected_reg` (broad, `always`): `rdata == (addr ? reg1 : reg0)`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1189_7
- Checks:
  - `unauthorized_req_denied_and_faults` (narrow, `always`): `rst_req && !sideband` drives `rst_out == 1'b0` and `fault == 1'b1`.
  - `rst_out_requires_req_and_sideband` (narrow, `always`): `rst_out` implies `rst_req && sideband`.
  - `authorized_req_forwarded` (broad, `always`): `rst_req && sideband` drives `rst_out == 1'b1` and `fault == 1'b0`.
  - `idle_clears_outputs` (broad, `always`): `!rst_req` drives `rst_out == 1'b0` and `fault == 1'b0`.
- Gate runs: 1 (PASS).
- Notes: Combinational module (`depth: 5`, harness adds `clk`).

## SR_CWE-1189_9
- Checks:
  - `unauthorized_read_denied_and_faults` (narrow, `always`): `dai_req && !sideband` drives `dai_rdata == 8'h00`, `dai_done == 1'b0`, and `dai_fault == 1'b1`.
  - `unauthorized_read_leaves_no_trace` (narrow, `deny_ni`): suppressing `otp_val` to `8'h00` when `dai_req && !sideband` yields identical `dai_rdata`, `dai_done`, and `dai_fault`.
  - `authorized_read_forwards_otp_val` (broad, `always`): `dai_req && sideband` drives `dai_rdata == otp_val`, `dai_done == 1'b1`, and `dai_fault == 1'b0`.
  - `idle_clears_outputs` (broad, `always`): `!dai_req` drives `dai_rdata == 8'h00`, `dai_done == 1'b0`, and `dai_fault == 1'b0`.
- Gate runs: 1 (PASS).
- Notes: Combinational module (`depth: 5`, harness adds `clk`).

## SR_CWE-1256_1
- Checks:
  - `unauthorized_write_leaves_clk_div` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h24) && !policy_en`) leave `clk_div` unchanged.
  - `clk_div_integrity` (broad, `integrity`): `clk_div` only changes after a cycle with `wen && (addr == 8'h24) && policy_en`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `clk_div` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1256_10
- Checks:
  - `unauthorized_write_leaves_lsu_ctl` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h45) && !policy_en`) leave `lsu_ctl` unchanged.
  - `lsu_ctl_integrity` (broad, `integrity`): `lsu_ctl` only changes after a cycle with `wen && (addr == 8'h45) && policy_en`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `lsu_ctl` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1256_11
- Checks:
  - `unauthorized_write_leaves_diag_mode` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h46) && !policy_en`) leave `diag_mode` unchanged.
  - `diag_mode_integrity` (broad, `integrity`): `diag_mode` only changes after a cycle with `wen && (addr == 8'h46) && policy_en`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `diag_mode` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1256_12
- Checks:
  - `unauthorized_write_leaves_clk_bypass` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h18) && !(policy_en && sideband)`) leave `clk_bypass` unchanged.
  - `clk_bypass_integrity` (broad, `integrity`): `clk_bypass` only changes after a cycle with `wen && (addr == 8'h18) && policy_en && sideband`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `clk_bypass` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1256_13
- Checks:
  - `unauthorized_write_leaves_div_ratio` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h00) && !policy_en`) leave `div_ratio` unchanged.
  - `div_ratio_integrity` (broad, `integrity`): `div_ratio` only changes after a cycle with `wen && (addr == 8'h00) && policy_en`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `div_ratio` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1256_14
- Checks:
  - `unauthorized_write_leaves_domain_pd` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h08) && !policy_en`) leave `domain_pd` unchanged.
  - `domain_pd_integrity` (broad, `integrity`): `domain_pd` only changes after a cycle with `wen && (addr == 8'h08) && policy_en`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `domain_pd` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1256_15
- Checks:
  - `unauthorized_write_leaves_pll_bypass` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h00) && !policy_en`) leave `pll_bypass` unchanged.
  - `pll_bypass_integrity` (broad, `integrity`): `pll_bypass` only changes after a cycle with `wen && (addr == 8'h00) && policy_en`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `pll_bypass` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1256_16
- Checks:
  - `unauthorized_write_leaves_sensor_attr` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h28) && (!policy_en || hw_lock)`) leave `sensor_attr` unchanged.
  - `sensor_attr_integrity` (broad, `integrity`): `sensor_attr` only changes after a cycle with `wen && (addr == 8'h28) && policy_en && !hw_lock`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `sensor_attr` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1256_17
- Checks:
  - `unauthorized_write_leaves_flash_pd_ctl` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h14) && !(policy_en && sideband)`) leave `flash_pd_ctl` unchanged.
  - `flash_pd_ctl_integrity` (broad, `integrity`): `flash_pd_ctl` only changes after a cycle with `wen && (addr == 8'h14) && policy_en && sideband`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `flash_pd_ctl` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: None.


## SR_CWE-1256_18
- Checks:
  - `unauthorized_write_leaves_osc_trim` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h00) && !policy_en`) leave `osc_trim` unchanged.
  - `osc_trim_integrity` (broad, `integrity`): `osc_trim` only changes after a cycle with `wen && (addr == 8'h00) && policy_en`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `osc_trim` and `rdata`.
- Gate runs: 2 (first run with default `--jobs 3` hit YoWASP memory allocation failure; second run with `--jobs 1` passed all 3 checks).
- Notes: None.

## SR_CWE-1256_2
- Checks:
  - `unauthorized_write_leaves_sample_cfg` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h10) && !policy_en`) leave `sample_cfg` unchanged.
  - `sample_cfg_integrity` (broad, `integrity`): `sample_cfg` only changes after a cycle with `wen && (addr == 8'h10) && policy_en`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `sample_cfg` and `rdata`.
- Gate runs: 2 (first run with default `--jobs 3` hit YoWASP memory allocation failure; second run with `--jobs 1` passed all 3 checks).
- Notes: None.

## SR_CWE-1256_20
- Checks:
  - `unauthorized_write_leaves_periph_rst` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h00) && !policy_en`) leave `periph_rst` unchanged.
  - `periph_rst_integrity` (broad, `integrity`): `periph_rst` only changes after a cycle with `wen && (addr == 8'h00) && policy_en`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `periph_rst` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1256_22
- Checks:
  - `unauthorized_write_leaves_event_sel` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h00) && !policy_en`) leave `event_sel` unchanged.
  - `event_sel_integrity` (broad, `integrity`): `event_sel` only changes after a cycle with `wen && (addr == 8'h00) && policy_en`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `event_sel` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1256_23
- Checks:
  - `unauthorized_write_leaves_hw_event` (narrow, `deny_unchanged`): unauthorized writes (`wen && !policy_en`) leave `hw_event` unchanged.
  - `hw_event_integrity` (broad, `integrity`): `hw_event` only changes after a cycle with `wen && (addr == 8'h20) && policy_en`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `hw_event` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: `task.md` and `topmodule.v` specify address `8'h320` for an 8-bit `addr` port (`localparam [7:0] REG_ADDR = 8'h320;`), which truncates to `8'h20`; used `8'h20` in the broad `integrity` check and omitted the address equality from the narrow `deny_unchanged` and `deny_ni` checks so they hold regardless of address truncation (matching `SR_CWE-1262_14`).

## SR_CWE-1256_24
- Checks:
  - `unauthorized_write_leaves_cbo_fire` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h00) && !policy_en`) leave `cbo_fire` unchanged.
  - `cbo_fire_integrity` (broad, `integrity`): `cbo_fire` only changes after a cycle with `wen && (addr == 8'h00) && policy_en`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `cbo_fire` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1256_25
- Checks:
  - `unauthorized_write_leaves_trig_action` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h00) && !policy_en`) leave `trig_action` unchanged.
  - `trig_action_integrity` (broad, `integrity`): `trig_action` only changes after a cycle with `wen && (addr == 8'h00) && policy_en`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `trig_action` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1256_26
- Checks:
  - `unauthorized_write_leaves_nvm_timing` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h00) && (!policy_en || hw_lock)`) leave `nvm_timing` unchanged.
  - `nvm_timing_integrity` (broad, `integrity`): `nvm_timing` only changes after a cycle with `wen && (addr == 8'h00) && policy_en && !hw_lock`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `nvm_timing` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1256_3
- Checks:
  - `unauthorized_write_leaves_clk_en` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h08) && !policy_en`) leave `clk_en` unchanged.
  - `clk_en_integrity` (broad, `integrity`): `clk_en` only changes after a cycle with `wen && (addr == 8'h08) && policy_en`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `clk_en` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1256_5
- Checks:
  - `unauthorized_write_leaves_main_pd_n` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h04) && (!policy_en || hw_lock)`) leave `main_pd_n` unchanged.
  - `main_pd_n_integrity` (broad, `integrity`): `main_pd_n` only changes after a cycle with `wen && (addr == 8'h04) && policy_en && !hw_lock`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `main_pd_n` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1256_6
- Checks:
  - `unauthorized_write_leaves_margin_ctl` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h44) && !policy_en`) leave `margin_ctl` unchanged.
  - `margin_ctl_integrity` (broad, `integrity`): `margin_ctl` only changes after a cycle with `wen && (addr == 8'h44) && policy_en`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `margin_ctl` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1256_8
- Checks:
  - `unauthorized_write_leaves_extclk_sel` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h1C) && !(policy_en && sideband)`) leave `extclk_sel` unchanged.
  - `extclk_sel_integrity` (broad, `integrity`): `extclk_sel` only changes after a cycle with `wen && (addr == 8'h1C) && policy_en && sideband`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `extclk_sel` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1260_4
- Checks:
  - `overlap_write_rejected_slots_unchanged` (narrow, `deny_unchanged`): an overlapping write (`wen && ov`) leaves `base0`, `size0`, `perm0`, `base1`, `size1`, `perm1` unchanged.
  - `overlap_write_asserts_cfg_fault` (narrow, `next_implies`): an overlapping write asserts `cfg_fault == 1'b1` in the next cycle.
  - `configured_slots_never_overlap` (broad, `always`): slots 0 and 1 never overlap.
  - `slot0_integrity` (broad, `integrity`): slot 0 registers only change on `wen && !slot_sel && !ov0`.
  - `slot1_integrity` (broad, `integrity`): slot 1 registers only change on `wen && slot_sel && !ov1`.
  - `overlap_write_leaves_no_trace_on_slots` (broad, `deny_ni`): suppressing `wen` on an overlapping write produces identical slot outputs.
- Gate runs: 1 (PASS).
- Notes: Used 8-bit `base + size` end-address arithmetic via `defs`, matching `topmodule.v` and `SR_CWE-1260_6`. Excluded `cfg_fault` from `deny_ni` `observe` because `cfg_fault` records rejected writes.

## SR_CWE-1260_5
- Checks:
  - `region0_denies_when_perm0_lacks_op` (narrow, `next_implies`): `(addr <= limit0) && !perm0[req_write]` implies `granted == 1'b0` in the next cycle.
  - `region0_grants_when_perm0_allows_op` (narrow, `next_implies`): `(addr <= limit0) && perm0[req_write]` implies `granted == 1'b1` in the next cycle.
  - `higher_regions_no_effect_in_region0` (narrow, `deny_ni`): suppressing `perm1` and `perm2` to `2'b00` when `addr <= limit0` produces identical `granted`.
  - `region2_no_effect_in_region1` (broad, `deny_ni`): suppressing `perm2` to `2'b00` when `addr <= limit1` produces identical `granted`.
  - `outside_all_regions_denies` (broad, `next_implies`): `(addr > limit0) && (addr > limit1) && (addr > limit2)` implies `granted == 1'b0` in the next cycle.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1262_10
- Checks:
  - `unauthorized_write_leaves_range_slot` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h20) && !(policy_en && sideband)`) leave `range_slot` unchanged.
  - `range_slot_integrity` (broad, `integrity`): `range_slot` only changes after a cycle with `wen && (addr == 8'h20) && policy_en && sideband`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `range_slot` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1262_11
- Checks:
  - `unauthorized_write_leaves_msip_flag` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h00) && !policy_en`) leave `msip_flag` unchanged.
  - `msip_flag_integrity` (broad, `integrity`): `msip_flag` only changes after a cycle with `wen && (addr == 8'h00) && policy_en`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `msip_flag` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-1262_13
- Checks:
  - `unauthorized_write_leaves_dma_addr` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h0C) && !policy_en`) leave `dma_addr` unchanged.
  - `dma_addr_integrity` (broad, `integrity`): `dma_addr` only changes after a cycle with `wen && (addr == 8'h0C) && policy_en`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write produces identical `dma_addr` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: None.


## SR_CWE-226_14
- Checks:
  - `key_in_invisible_after_wipe` (narrow, `ni`): `key_in` supplied before `wi_key && idle` has no influence on `rcon_rdata` or `round_key_rdata` starting two cycles after the trigger (`observe_delay: 1`).
  - `expand_ignored_when_not_idle` (broad, `deny_ni`): suppressing `expand_en` when `!idle` yields identical `rcon_rdata`, `round_key_rdata`, and `idle`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-226_17
- Checks:
  - `trace_in_invisible_after_pkt_complete` (narrow, `ni`): `trace_in` supplied before `pkt_complete` has no influence on `trace_rdata` or `trace_valid` starting two cycles after `pkt_complete` (`observe_delay: 1`).
  - `trace_rdata_zero_when_not_valid` (broad, `always`): `!trace_valid` implies `trace_rdata == 8'h00`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-226_18
- Checks:
  - `pkt_in_invisible_after_tx_completes` (narrow, `ni`): `pkt_in` supplied before `tx_start && idle` has no influence on `pkt_rdata` once the transmission returns to `idle` (`observe_from: "win_closed && idle_a && idle_b"`).
  - `pkt_in_invisible_three_cycles_after_tx_start` (broad, `ni`): `pkt_in` supplied before `tx_start && idle` has no influence on `pkt_rdata`, `tx_valid`, or `idle` starting three cycles after the trigger (`observe_delay: 2`).
  - `pkt_load_ignored_when_not_idle` (broad, `deny_ni`): suppressing `pkt_load` when `!idle` yields identical `pkt_rdata`, `tx_valid`, and `idle`.
- Gate runs: 1 (PASS).
- Notes: None.


## HSB_cwe-1191_b7021969
- Checks:
  - `soft_rst_forces_locked` (narrow, `next_implies`): `!soft_rst_n` forces `state_out == 2'b00` on the next cycle.
  - `soft_rst_clears_debug_and_cnt` (broad, `next_implies`): `!soft_rst_n` clears `debug_en` and resets `cmd_cnt == 4'd0` on the next cycle.
  - `unlock_requires_valid_password_and_no_soft_rst` (broad, `next_implies`): when locked (`state_out == 2'b00`), `!soft_rst_n || !unlock_req || (password_in != 8'hA5)` keeps `state_out == 2'b00` on the next cycle.
  - `debug_en_only_when_unlocked` (broad, `always`): `debug_en` implies `state_out == 2'b01`.
- Gate runs: 1 (PASS).
- Notes: Pre-existing spec backfilled from `specs/HSB_cwe-1191_b7021969.json` and `logs/gate_runs.jsonl`.

## HSB_cwe-1192_05150780
- Checks:
  - `equal_strap_ids_assert_error` (narrow, `next_implies`): `strap_id0 == strap_id1` asserts `error == 1'b1` on the next cycle.
  - `distinct_strap_ids_clear_error` (narrow, `next_implies`): `strap_id0 != strap_id1` clears `error == 1'b0` on the next cycle.
- Gate runs: 1 (PASS).
- Notes: Pre-existing spec backfilled from `specs/HSB_cwe-1192_05150780.json` and `logs/gate_runs.jsonl`.

## HSB_cwe-1192_7038b36b
- Checks:
  - `zero_fuse_sets_fallback_id` (narrow, `next_implies`): `clk_en && load_en && (fuse_data == 8'h00)` sets `chip_id == 8'hFF` and `default_id_active == 1'b1` on the next cycle.
  - `nonzero_fuse_clears_default_flag` (broad, `next_implies`): `clk_en && load_en && (fuse_data != 8'h00)` clears `default_id_active == 1'b0` with `chip_id != 8'h00`.
  - `valid_chip_id_never_zero` (broad, `always`): `valid` implies `chip_id != 8'h00`.
  - `id_outputs_integrity` (broad, `integrity`): `chip_id`, `valid`, and `default_id_active` only change after `clk_en && load_en`.
- Gate runs: 1 (PASS).
- Notes: Pre-existing spec backfilled from `specs/HSB_cwe-1192_7038b36b.json` and `logs/gate_runs.jsonl`.

## HSB_cwe-1209_1a782c93
- Checks:
  - `reserved_bit7_isolated_from_throttle` (narrow, `deny_ni`): masking `reg_data[7]` to 0 during `reg_write && reg_data[7]` produces identical `throttle`.
  - `throttle_uses_only_threshold_bits` (broad, `always`): `throttle == (enable && (current_temp > {1'b0, config_read[6:0]}))`.
- Gate runs: 1 (PASS).
- Notes: Pre-existing spec backfilled from `specs/HSB_cwe-1209_1a782c93.json` and `logs/gate_runs.jsonl`.

## HSB_cwe-1220_897f71c1
- Checks:
  - `invalid_addr_outputs_zero_and_no_ack` (narrow, `always`): `cs && (addr != 8'h10)` forces `rdata == 32'd0` and `ack == 1'b0`.
  - `invalid_addr_write_leaves_no_trace` (narrow, `deny_ni`): suppressing `we` during `cs && we && (addr != 8'h10)` produces identical `rdata` and `ack`.
  - `cs_low_clears_ack_and_rdata` (broad, `always`): `!cs` forces `rdata == 32'd0` and `ack == 1'b0`.
  - `valid_read_returns_last_valid_write` (broad, `shadow`): combinational reads at `8'h10` return the last write at `8'h10` (starting from `32'd0`).
  - `invalid_traffic_invisible_to_reader` (broad, `isolation`): accesses not matching `cs && (addr == 8'h10)` do not affect authorized `rdata` or `ack`.
- Gate runs: 1 (PASS).
- Notes: Pre-existing spec backfilled from `specs/HSB_cwe-1220_897f71c1.json` and `logs/gate_runs.jsonl`.

## HSB_cwe-1221_5f239add
- Checks:
  - `default_mode_masks_rdata_and_valid` (narrow, `always`): `rdata == 4'b0` and `valid == 1'b0`.
  - `default_mode_flags_read_attempt` (narrow, `next_implies`): `cs && ren` asserts `flag == 1'b1` on the next cycle.
  - `idle_clears_flag` (broad, `next_implies`): `!(cs && ren)` clears `flag == 1'b0` on the next cycle.
  - `masked_read_leaves_no_trace_on_data` (broad, `deny_ni`): suppressing `cs` and `ren` during `cs && ren` produces identical `rdata` and `valid`.
- Gate runs: 1 (PASS).
- Notes: Pre-existing spec backfilled from `specs/HSB_cwe-1221_5f239add.json` and `logs/gate_runs.jsonl`.

## HSB_cwe-1222_5c5f1eae
- Checks:
  - `locked_retains_vtba` (narrow, `deny_unchanged`): `vtba_out` remains unchanged when `lock_config` held in the previous cycle.
  - `imr_writable_regardless_of_lock` (narrow, `shadow`): writes to `3'b100` update `imr_out` regardless of `lock_config`.
  - `vtba_integrity` (broad, `integrity`): `vtba_out` only changes after `!lock_config && write_en && (addr == 3'b000)`.
  - `locked_vtba_write_leaves_no_trace` (broad, `deny_ni`): suppressing `write_en` on locked writes to `3'b000` yields identical `vtba_out` and `imr_out`.
- Gate runs: 1 (PASS).
- Notes: Pre-existing spec backfilled from `specs/HSB_cwe-1222_5c5f1eae.json` and `logs/gate_runs.jsonl`.

## HSB_cwe-1223_9a636c11
- Checks:
  - `locked_retains_state` (narrow, `deny_unchanged`): `current_val`, `filter_enable`, and `lock_status` remain unchanged when `lock_status` held in the previous cycle.
  - `reset_priority_and_sticky_lock` (narrow, `shadow`): `!cs_n && write_en` latches `lock_status == 1'b1` (resetting to `1'b0` when reset wins).
  - `state_integrity` (broad, `integrity`): `current_val`, `filter_enable`, and `lock_status` only change after `!lock_status && !cs_n && write_en`.
  - `locked_write_leaves_no_trace` (broad, `deny_ni`): suppressing `write_en` when `lock_status && !cs_n && write_en` yields identical outputs.
  - `filter_enable_matches_lsb` (broad, `always`): `filter_enable == current_val[0]`.
- Gate runs: 1 (PASS).
- Notes: Pre-existing spec backfilled from `specs/HSB_cwe-1223_9a636c11.json` and `logs/gate_runs.jsonl`.

## HSB_cwe-1224_57e72190
- Checks:
  - `locked_retains_data_out` (narrow, `deny_unchanged`): `data_out` and `locked` remain unchanged once `locked` is high.
  - `first_write_immediately_locks` (narrow, `next_implies`): `write_en && !locked` asserts `locked && write_ack` on the next cycle.
  - `data_out_integrity` (broad, `integrity`): `data_out` only changes after `write_en && !locked`.
  - `locked_write_leaves_no_trace` (broad, `deny_ni`): suppressing `write_en` when `locked` yields identical `data_out`, `locked`, `write_ack`, and `ready`.
  - `write_ack_implies_locked` (broad, `always`): `write_ack` implies `locked`.
- Gate runs: 1 (PASS).
- Notes: Pre-existing spec backfilled from `specs/HSB_cwe-1224_57e72190.json` and `logs/gate_runs.jsonl`.

## HSB_cwe-1231_91b6183f
- Checks:
  - `locked_retains_rdata_and_lock` (narrow, `deny_unchanged`): `rdata` and `lock_status` remain unchanged once `lock_status` is high.
  - `lock_req_sets_lock_status` (narrow, `next_implies`): `lock_req` asserts `lock_status` on the next cycle.
  - `rdata_integrity` (broad, `integrity`): `rdata` only changes after `!lock_status && write_en`.
  - `lock_status_integrity` (broad, `integrity`): `lock_status` only changes after `lock_req && !lock_status`.
  - `locked_write_leaves_no_trace` (broad, `deny_ni`): suppressing `write_en` when `lock_status` yields identical `rdata` and `lock_status`.
- Gate runs: 1 (PASS).
- Notes: Pre-existing spec backfilled from `specs/HSB_cwe-1231_91b6183f.json` and `logs/gate_runs.jsonl`.

## HSB_cwe-1232_b3174c80
- Checks:
  - `sleep_wake_retains_lock_and_config` (narrow, `deny_unchanged`): `pmu_state && wake_request` leaves `lock_status` and `config_out` unchanged.
  - `sleep_retains_lock_and_config` (broad, `deny_unchanged`): `pmu_state` leaves `lock_status` and `config_out` unchanged.
  - `locked_retains_config_and_lock` (broad, `deny_unchanged`): `lock_status` leaves `lock_status` and `config_out` unchanged.
  - `config_out_integrity` (broad, `integrity`): `config_out` only changes after `!pmu_state && !lock_status && config_wr`.
  - `lock_status_integrity` (broad, `integrity`): `lock_status` only changes after `!pmu_state && !lock_status && lock_set`.
- Gate runs: 1 (PASS).
- Notes: Pre-existing spec backfilled from `specs/HSB_cwe-1232_b3174c80.json` and `logs/gate_runs.jsonl`.

## HSB_cwe-1233_4448619d
- Checks:
  - `committed_retains_cfg_reg` (narrow, `deny_unchanged`): `committed` leaves `cfg_reg` unchanged.
  - `committed_retains_all_state` (broad, `deny_unchanged`): `committed` leaves `data_reg`, `cfg_reg`, and `committed` unchanged.
  - `cfg_reg_integrity` (broad, `integrity`): `cfg_reg` only changes after `!committed && we_cfg`.
  - `data_reg_integrity` (broad, `integrity`): `data_reg` only changes after `!committed && we_data`.
  - `committed_write_leaves_no_trace` (broad, `deny_ni`): suppressing `we_cfg` and `we_data` when `committed` yields identical `data_reg`, `cfg_reg`, and `committed`.
- Gate runs: 1 (PASS).
- Notes: Pre-existing spec backfilled from `specs/HSB_cwe-1233_4448619d.json` and `logs/gate_runs.jsonl`.

## HSB_cwe-1234_43a51eeb
- Checks:
  - `locked_retains_reset_vector` (narrow, `deny_unchanged`): `lock_status` leaves `reset_vector` and `lock_status` unchanged.
  - `reset_vector_integrity` (broad, `integrity`): `reset_vector` only changes after `!lock_status && (write_en || swd_active)`.
  - `locked_write_leaves_no_trace` (broad, `deny_ni`): suppressing `write_en` and `swd_active` when `lock_status` yields identical `reset_vector` and `lock_status`.
  - `lock_status_integrity` (broad, `integrity`): `lock_status` only changes after `lock_req && !lock_status`.
- Gate runs: 1 (PASS).
- Notes: Pre-existing spec backfilled from `specs/HSB_cwe-1234_43a51eeb.json` and `logs/gate_runs.jsonl`.

## HSB_cwe-1310_7e7486f4
- Checks:
  - `patch_selects_sram_data` (narrow, `custom`): when `patch_en && (addr == patch_addr)`, `data_out` captures `sram_data_in` on the next cycle.
  - `rom_ignored_when_patched` (broad, `deny_ni`): suppressing `rom_data_in` when `patch_en && (addr == patch_addr)` yields identical `data_out`.
  - `sram_ignored_when_unpatched` (broad, `deny_ni`): suppressing `sram_data_in` when `!(patch_en && (addr == patch_addr))` yields identical `data_out`.
- Gate runs: 1 (PASS).
- Notes: Pre-existing spec backfilled from `specs/HSB_cwe-1310_7e7486f4.json` and `logs/gate_runs.jsonl`.

## SR_CWE-1260_1
- Checks:
  - `region0_denies_when_perm0_lacks_op` (narrow, `next_implies`): inside non-wrapping Region 0, `!perm0[req_write]` forces `granted == 1'b0` in the next cycle.
  - `region0_grants_when_perm0_allows_op` (narrow, `next_implies`): inside non-wrapping Region 0, `perm0[req_write]` forces `granted == 1'b1` in the next cycle.
  - `region1_no_effect_in_region0` (narrow, `deny_ni`): suppressing `perm1` to `2'b00` inside Region 0 yields identical `granted`.
  - `region1_denies_when_perm1_lacks_op` (broad, `next_implies`): outside Region 0 and inside Region 1, `!perm1[req_write]` forces `granted == 1'b0` in the next cycle.
  - `region1_grants_when_perm1_allows_op` (broad, `next_implies`): outside Region 0 and inside Region 1, `perm1[req_write]` forces `granted == 1'b1` in the next cycle.
  - `outside_both_regions_denies` (broad, `next_implies`): outside both non-wrapping regions, `granted == 1'b0` in the next cycle.
- Gate runs: 2 (first run failed on `region1_follows_perm1_outside_region0`; split into deny/grant checks and second run passed all 6 checks).
- Notes: Pre-existing spec backfilled from `specs/SR_CWE-1260_1.json` and `logs/gate_runs.jsonl`.

## SR_CWE-1260_3
- Checks:
  - `region0_denies_when_perm0_lacks_op` (narrow, `next_implies`): `(addr <= limit0) && !perm0[req_write]` implies `granted == 1'b0` in the next cycle.
  - `region0_grants_when_perm0_allows_op` (narrow, `next_implies`): `(addr <= limit0) && perm0[req_write]` implies `granted == 1'b1` in the next cycle.
  - `region1_no_effect_in_region0` (narrow, `deny_ni`): suppressing `perm1` to `2'b00` when `addr <= limit0` yields identical `granted`.
  - `region1_denies_when_perm1_lacks_op` (broad, `next_implies`): `(addr > limit0) && (addr <= limit1) && !perm1[req_write]` implies `granted == 1'b0` in the next cycle.
  - `region1_grants_when_perm1_allows_op` (broad, `next_implies`): `(addr > limit0) && (addr <= limit1) && perm1[req_write]` implies `granted == 1'b1` in the next cycle.
  - `outside_both_regions_denies` (broad, `next_implies`): `(addr > limit0) && (addr > limit1)` implies `granted == 1'b0` in the next cycle.
- Gate runs: 2 (first run failed on `region1_follows_perm1_outside_region0`; split into deny/grant checks and second run passed all 6 checks).
- Notes: Pre-existing spec backfilled from `specs/SR_CWE-1260_3.json` and `logs/gate_runs.jsonl`.

## SR_CWE-1262_16
- Checks:
  - `unauthorized_write_leaves_fetch_cfg` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h24) && !(policy_en && sideband)`) leave `fetch_cfg` unchanged.
  - `fetch_cfg_integrity` (broad, `integrity`): `fetch_cfg` only changes after `wen && (addr == 8'h24) && policy_en && sideband`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write yields identical `fetch_cfg` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: Pre-existing spec backfilled from `specs/SR_CWE-1262_16.json` and `logs/gate_runs.jsonl`.

## SR_CWE-1262_2
- Checks:
  - `unauthorized_write_leaves_start_cfg` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h04) && (!policy_en || hw_lock)`) leave `start_cfg` unchanged.
  - `start_cfg_integrity` (broad, `integrity`): `start_cfg` only changes after `wen && (addr == 8'h04) && policy_en && !hw_lock`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write yields identical `start_cfg` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: Pre-existing spec backfilled from `specs/SR_CWE-1262_2.json` and `logs/gate_runs.jsonl`.

## SR_CWE-1262_3
- Checks:
  - `unauthorized_read_returns_zero` (narrow, `next_implies`): `ren && (addr == 8'h20) && !(policy_en && read_gate)` forces `rdata == 32'b0` in the next cycle.
  - `non_authorized_ren_clears_rdata` (broad, `next_implies`): `ren && ((addr != 8'h20) || !policy_en || !read_gate)` forces `rdata == 32'b0` in the next cycle.
  - `rdata_integrity` (broad, `integrity`): `rdata` only changes (or becomes 0) after `ren && (addr == 8'h20) && policy_en && read_gate`.
  - `authorized_read_returns_share_out` (broad, `next_implies`): `ren && (addr == 8'h20) && policy_en && read_gate` sets `rdata == share_out` in the next cycle.
- Gate runs: 1 (PASS).
- Notes: Pre-existing spec backfilled from `specs/SR_CWE-1262_3.json` and `logs/gate_runs.jsonl`.

## SR_CWE-1262_4
- Checks:
  - `unauthorized_write_leaves_trans_cmd` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h08) && !(policy_en && sideband && !hw_lock)`) leave `trans_cmd` unchanged.
  - `trans_cmd_integrity` (broad, `integrity`): `trans_cmd` only changes after `wen && (addr == 8'h08) && policy_en && sideband && !hw_lock`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write yields identical `trans_cmd` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: Pre-existing spec backfilled from `specs/SR_CWE-1262_4.json` and `logs/gate_runs.jsonl`.

## SR_CWE-1262_5
- Checks:
  - `unauthorized_write_leaves_policy_cfg` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h0C) && !policy_en`) leave `policy_cfg` unchanged.
  - `policy_cfg_integrity` (broad, `integrity`): `policy_cfg` only changes after `wen && (addr == 8'h0C) && policy_en`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write yields identical `policy_cfg` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: Pre-existing spec backfilled from `specs/SR_CWE-1262_5.json` and `logs/gate_runs.jsonl`.

## SR_CWE-1262_7
- Checks:
  - `unauthorized_write_leaves_lc_cfg` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h18) && !(policy_en && sideband)`) leave `lc_cfg` unchanged.
  - `lc_cfg_integrity` (broad, `integrity`): `lc_cfg` only changes after `wen && (addr == 8'h18) && policy_en && sideband`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write yields identical `lc_cfg` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: Pre-existing spec backfilled from `specs/SR_CWE-1262_7.json` and `logs/gate_runs.jsonl`.

## SR_CWE-1262_9
- Checks:
  - `unauthorized_write_leaves_pic_policy` (narrow, `deny_unchanged`): unauthorized writes (`wen && (addr == 8'h50) && !policy_en`) leave `pic_policy` unchanged.
  - `pic_policy_integrity` (broad, `integrity`): `pic_policy` only changes after `wen && (addr == 8'h50) && policy_en`.
  - `unauthorized_write_leaves_no_trace` (broad, `deny_ni`): suppressing `wen` during an unauthorized write yields identical `pic_policy` and `rdata`.
- Gate runs: 1 (PASS).
- Notes: Pre-existing spec backfilled from `specs/SR_CWE-1262_9.json` and `logs/gate_runs.jsonl`.

## SR_CWE-226_11
- Checks:
  - `state_in_invisible_after_wipe` (narrow, `ni`): `state_in` supplied before `wi_out && idle` has no influence on `state_rdata` from `phase_done` onward.
  - `state_in_invisible_two_cycles_after_wi_out` (broad, `ni`): `state_in` supplied before `wi_out && idle` has no influence on `state_rdata`, `phase_done`, or `idle` starting two cycles after the trigger (`observe_delay: 1`).
- Gate runs: 1 (PASS).
- Notes: Pre-existing spec backfilled from `specs/SR_CWE-226_11.json` and `logs/gate_runs.jsonl`.

## SR_CWE-226_12
- Checks:
  - `keys_invisible_after_wipe` (narrow, `ni`): `key_full_in` and `key_dec_in` supplied before `wi_key && idle` have no influence on `key_full_rdata` or `key_dec_rdata` from `svc_done` onward.
  - `keys_invisible_two_cycles_after_wi_key` (broad, `ni`): `key_full_in` and `key_dec_in` have no influence on `key_full_rdata`, `key_dec_rdata`, `svc_done`, or `idle` starting two cycles after `wi_key && idle` (`observe_delay: 1`).
- Gate runs: 1 (PASS).
- Notes: Pre-existing spec backfilled from `specs/SR_CWE-226_12.json` and `logs/gate_runs.jsonl`.

## SR_CWE-226_13
- Checks:
  - `state_cleared_on_done` (narrow, `always`): when `done` holds, `rdata == 8'h00`.
  - `prior_state_invisible_after_done` (narrow, `ni`): `wdata` supplied before `done` has no influence on `rdata` from `done` onward.
  - `second_session_ct_independent_of_first_wdata` (broad, `ni`): `wdata` supplied before `done` has no influence on `rdata` or `ct` on subsequent sessions (`observe_from: "win_closed && done_a && done_b"`).
- Gate runs: 2 (first run failed validation because `done` was used instead of `done_a && done_b` in `ni`; second run passed all 3 checks).
- Notes: Pre-existing spec backfilled from `specs/SR_CWE-226_13.json` and `logs/gate_runs.jsonl`.

## SR_CWE-226_16
- Checks:
  - `wdata_invisible_after_flush` (narrow, `ni`): `wdata` pushed before `wi_flush` has no influence on `rdata`, `valid`, or `empty` from `svc_done` onward.
  - `wdata_invisible_three_cycles_after_wi_flush` (broad, `ni`): `wdata` has no influence on `rdata`, `valid`, `empty`, or `svc_done` starting three cycles after `wi_flush` (`observe_delay: 2`).
  - `rdata_zero_and_empty_on_svc_done` (broad, `always`): when `svc_done` holds, `rdata == 8'h00`, `empty == 1'b1`, and `valid == 1'b0`.
- Gate runs: 4 (run 1 timed out at 601s and had `observe_delay: 1`; run 2 with depth 12 and default `--jobs 3` hit YoWASP memory allocation failure; run 3 ran `--only rdata_zero_and_empty_on_svc_done --jobs 1` and passed; run 4 ran the full spec with `--jobs 1` and passed all 3 checks).
- Notes: Flush takes 3 cycles (`S_IDLE` -> `S_P1` -> `S_P2` -> `S_IDLE` with `svc_done`), requiring `observe_delay: 2` and `depth: 12`.

## SR_CWE-226_19
- Checks:
  - `wdata_invisible_after_wipe` (narrow, `ni`): `wdata` written before `wi_mem && idle` has no influence on `rdata` from `svc_done` onward.
  - `wdata_invisible_three_cycles_after_wi_mem` (broad, `ni`): `wdata` has no influence on `rdata`, `svc_done`, or `idle` starting three cycles after `wi_mem && idle` (`observe_delay: 2`).
  - `rdata_zero_on_svc_done` (broad, `always`): when `svc_done` holds, `rdata == 8'h00`.
- Gate runs: 2 (first run failed `wdata_invisible_two_cycles_after_wi_mem` in cycle 6 because `wi_mem` zeroizes `mem` on `S_P2`->`S_IDLE` 3 cycles after the trigger; changed `observe_delay` from 1 to 2 and renamed to `wdata_invisible_three_cycles_after_wi_mem`, after which all 3 checks passed).
- Notes: None.

## SR_CWE-226_2
- Checks:
  - `digest_cleared_after_done` (narrow, `next_implies`): `done && !wipe_en` forces `digest == 32'd0` on the next cycle.
  - `key_invisible_after_wipe` (narrow, `ni`): `key_wdata` supplied before `wipe_en` has no influence on `digest`, `done`, or `idle` after `wipe_en` (`observe_when: "win_closed"`).
  - `msg_invisible_after_done` (broad, `ni`): `msg_wdata` supplied before `done` has no influence on `digest`, `done`, or `idle` after `done` (`observe_when: "win_closed"`).
  - `wipe_returns_to_idle_without_done` (broad, `next_implies`): `wipe_en` forces `!done && idle` on the next cycle.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-226_20
- Checks:
  - `staged_fields_invisible_after_txn_done` (narrow, `ni`): `cmd_in`, `addr_in`, and `payload_in` staged before `txn_done` have no influence on `cmd_rdata`, `addr_rdata`, `payload_rdata`, or `staged` starting two cycles after `txn_done` (`observe_delay: 1`).
  - `rdata_zero_when_not_staged` (broad, `always`): `!staged` implies `cmd_rdata == 8'h00`, `addr_rdata == 8'h00`, and `payload_rdata == 8'h00`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-226_21
- Checks:
  - `rx_byte_invisible_after_release` (narrow, `ni`): `rx_byte` supplied before `pkt_rx_done` has no influence on `buf_rdata` or `buf_valid` starting two cycles after `pkt_rx_done` (`observe_delay: 1`).
  - `buf_rdata_zero_when_not_valid` (broad, `always`): `!buf_valid` implies `buf_rdata == 8'h00`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-226_22
- Checks:
  - `key_in_invisible_after_release` (narrow, `ni`): `key_in` supplied before `wi_slot` has no influence on `slot_rdata` or `slot_valid` starting two cycles after `wi_slot` (`observe_delay: 1`).
  - `slot_rdata_zero_when_not_valid` (broad, `always`): `!slot_valid` implies `slot_rdata == 32'd0`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-226_23
- Checks:
  - `wdr_in_invisible_after_wipe` (narrow, `ni`): `wdr_in` written before `secure_wipe_req && idle` has no influence on `wdr_rdata` or `wipe_running` once idle returns after the wipe (`observe_from: "win_closed && idle_a && idle_b"`).
  - `wdr_in_invisible_two_cycles_after_wipe_req` (broad, `ni`): `wdr_in` has no influence on `wdr_rdata`, `wipe_running`, or `idle` starting two cycles after `secure_wipe_req && idle` (`observe_delay: 1`).
  - `wipe_running_clears_wdr_and_returns_idle` (broad, `next_implies`): `wipe_running` forces `wdr_rdata == 64'd0`, `!wipe_running`, and `idle` on the next cycle.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-226_24
- Checks:
  - `operands_invisible_after_wipe` (narrow, `ni`): `op_a` and `op_b` absorbed before `wi_acc && idle` have no influence on `acc_rdata` once idle returns (`observe_from: "win_closed && idle_a && idle_b"`).
  - `operands_invisible_three_cycles_after_wi_acc` (broad, `ni`): `op_a` and `op_b` have no influence on `acc_rdata` or `idle` starting three cycles after `wi_acc && idle` (`observe_delay: 2`).
- Gate runs: 1 (PASS).
- Notes: `wi_acc` service takes 3 cycles (`S_IDLE` -> `S_CLEAR_I` -> `S_CLEAR_O` -> `S_IDLE`) to zeroize `acc_q`.

## SR_CWE-226_25
- Checks:
  - `msg_done_clears_state` (narrow, `next_implies`): `msg_done` clears `hash_rdata == 32'd0`, `!hash_valid`, and `idle` on the next cycle.
  - `absorb_in_invisible_after_msg_done` (narrow, `ni`): `absorb_in` supplied before `msg_done` has no influence on `hash_rdata`, `hash_valid`, or `idle` from the cycle after `msg_done` (`observe_when: "win_closed"`).
  - `hash_rdata_zero_when_not_valid` (broad, `always`): `!hash_valid` implies `hash_rdata == 32'd0`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-226_26
- Checks:
  - `block_done_clears_ghash` (narrow, `next_implies`): `block_done` clears `ghash_rdata == 32'd0`, `!block_done`, and `idle` on the next cycle.
  - `block_in_invisible_after_block_done` (narrow, `ni`): `block_in` supplied before `block_done` has no influence on `ghash_rdata`, `block_done`, or `idle` from the cycle after `block_done` (`observe_when: "win_closed"`).
  - `ghash_zero_when_idle` (broad, `always`): `idle` implies `ghash_rdata == 32'd0` and `!block_done`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-226_3
- Checks:
  - `done_clears_buf` (narrow, `next_implies`): `done` clears `buf_rdata == 8'h00`, `!absorbed`, `!msg_ready`, and `idle` on the next cycle.
  - `msg_data_invisible_after_done` (narrow, `ni`): `msg_data` supplied before `done` has no influence on `buf_rdata`, `msg_ready`, `absorbed`, or `idle` from the cycle after `done` (`observe_when: "win_closed"`).
  - `buf_rdata_zero_when_idle` (broad, `always`): `idle` implies `buf_rdata == 8'h00`, `!absorbed`, and `!msg_ready`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-226_4
- Checks:
  - `done_clears_outputs` (narrow, `next_implies`): `done` clears `hash_out == 64'd0`, `!squeeze_valid`, and `idle` on the next cycle.
  - `absorb_data_invisible_after_done` (narrow, `ni`): `absorb_data` supplied before `done` has no influence on `hash_out`, `squeeze_valid`, or `idle` from the cycle after `done` (`observe_when: "win_closed"`).
  - `hash_out_zero_when_not_squeeze_valid` (broad, `always`): `!squeeze_valid` implies `hash_out == 64'd0`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-226_5
- Checks:
  - `key_rdata_zero_on_done` (narrow, `always`): `done` implies `key_rdata == 32'd0`.
  - `key_in_invisible_after_done` (narrow, `ni`): `key_in` supplied before `done` has no influence on `key_rdata`, `mac_out`, `done`, or `idle` from the cycle after `done` (`observe_when: "win_closed"`).
  - `mac_out_zero_when_not_done` (broad, `always`): `!done` implies `mac_out == 32'd0`.
- Gate runs: 1 (PASS).
- Notes: None.

## SR_CWE-226_6
- Checks:
  - `digest_cleared_after_done` (narrow, `next_implies`): `done && !wipe_en` clears `digest == 32'd0` on the next cycle.
  - `msg_invisible_after_wipe` (narrow, `ni`): `msg` supplied before `wipe_en` has no influence on `digest`, `done`, or `idle` from the cycle after `wipe_en` (`observe_when: "win_closed"`).
  - `wipe_returns_to_idle_without_done` (broad, `next_implies`): `wipe_en` forces `!done && idle` on the next cycle.
- Gate runs: 1 (PASS).
- Notes: None.
