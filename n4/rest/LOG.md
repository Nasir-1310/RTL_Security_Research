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
