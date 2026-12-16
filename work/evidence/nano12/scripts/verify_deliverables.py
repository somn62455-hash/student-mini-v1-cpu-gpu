#!/usr/bin/env python3
"""Quick one-command verification of the frozen CPU deliverables on D:."""
import hashlib, json, sys
from pathlib import Path

ROOT = Path('/mnt/d/student-mini-v1-cpu-gpu')
EV = ROOT / 'work' / 'evidence'
PH = ROOT / 'work_phys' / 'final_dfi2_pdnfix'
checks = []

def check(name, cond, detail=''):
    checks.append((name, bool(cond), detail))
    print(('PASS' if cond else 'FAIL'), name, detail)

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()

base = json.loads((EV / 'base_1000.json').read_text(encoding='utf-8'))
opt = json.loads((EV / 'opt1_1000.json').read_text(encoding='utf-8'))
check('base_rtl_1000_zero_mismatch', base['records'] == 1000 and base['bit_mismatches'] == 0 and base['status_mismatches'] == 0)
check('opt_rtl_1000_zero_mismatch', opt['records'] == 1000 and opt['bit_mismatches'] == 0 and opt['status_mismatches'] == 0)
check('opt_rtl_input_sha_metadata', opt.get('input_sha256') == 'baafeaeb6b75e03a6df72a6841d043140154d74bfcbede6011eaf69948c83bf6')

nano = json.loads((EV / 'nano12' / 'results.json').read_text(encoding='utf-8'))
fr = [r for r in nano if r.get('expected_tokens') is not None]
check('nano_frozen_12_exact', len(fr) == 12 and all(r['token_match'] and r['status'] == 0 for r in fr),
      f"{sum(1 for r in fr if r['token_match'])}/{len(fr)}")

rep = json.loads((EV / 'final_dfi2_pdnfix' / 'logs' / '6_report.json').read_text(encoding='utf-8'))
check('orfs_6_report_complete', len(rep) >= 70 and rep.get('finish__flow__errors__count') == 0 and rep.get('finish__flow__warnings__count') == 0,
      f"keys={len(rep)}")
audit = (EV / 'final_dfi2_pdnfix' / 'audit_route.log').read_text(errors='replace')
check('pdn_vdd_vss_pass', 'PLATFORM_AUDIT_PDN net=VDD status=PASS' in audit and 'PLATFORM_AUDIT_PDN net=VSS status=PASS' in audit)
check('audit_antenna_zero', 'PLATFORM_AUDIT_ANTENNA nets=0' in audit)
check('drc_antenna_reports_empty', (EV / 'final_dfi2_pdnfix' / 'reports' / '5_route_drc.rpt').stat().st_size == 0 and
      (EV / 'final_dfi2_pdnfix' / 'reports' / 'drt_antennas.log').stat().st_size == 0)
ver = json.loads((EV / 'versions.json').read_text(encoding='utf-8'))
for ext in ('v', 'sdc', 'def', 'spef', 'odb'):
    p = PH / f'6_final.{ext}'
    want = ver['physical_final']['final_sha256'][f'6_final.{ext}']
    check(f'6_final.{ext}_sha256', p.exists() and sha(p) == want, sha(p)[:12] if p.exists() else 'missing')
check('final_metrics_setup_hold', ver['physical_final']['setup_wns_ns'] > 0 and ver['physical_final']['hold_wns_ns'] > 0)
check('pdn_status_pass', ver['physical_final']['pdn_audit'].startswith('PASS:'))
print(f"\nSUMMARY {sum(1 for _, ok, _ in checks if ok)}/{len(checks)} PASS")
sys.exit(0 if all(ok for _, ok, _ in checks) else 1)
