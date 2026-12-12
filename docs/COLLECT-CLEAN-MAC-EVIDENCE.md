# Collect an existing clean-Mac run

Use `scripts/collect-clean-mac-evidence.py` to collect compact evidence from the
[reported GUI baseline](CLEAN-MAC-RESULT-20261211.md). It reads existing records,
hashes selected inputs and recomputes checks on existing CSVs. It does not
install, rebuild, simulate, operate OMEdit or upload files.

Keep the tested recipe checkout at `a730697ae6ebade4ff980a30eb4c6e977a9144f0`.
If obtaining this script from a later commit, copy it to a separate local tools
folder; do not update the tested checkout just to run collection. Record the
collector's SHA256 independently of the binary-producing recipe commit.

From that tools folder, with the existing Homebrew Python:

```bash
/opt/homebrew/bin/python3 -I collect-clean-mac-evidence.py \
  --repo "$HOME/Developer/om-macos" \
  --setup-run "$HOME/Developer/om-macos-setup/runs/run.zRmkAd" \
  --build-root "$HOME/Developer/om-macos-build-20261211-175925" \
  --output "$HOME/Developer/om-macos-collected-$(date -u +%Y%m%dT%H%M%SZ)"
```

The output must be new, unsynced and outside the inputs. Every attempt keeps its
own output. Confirm the input locations belong to the intended run. The default
paths above describe the December 11 run, not every installation.

| Exit | Meaning |
| --- | --- |
| 0 | Required collection checks passed; no new build or GUI run is implied |
| 2 | Package produced, with missing, ambiguous or failed evidence explicitly listed |
| 1 | A path/usage/collection error prevented normal completion |

The package contains `evidence.json`, `SUMMARY.md` and `SHA256SUMS.txt`. Inputs
are bound by hash under stable labels; arbitrary log text, absolute account
paths, binaries and screenshots are not copied. Generated JSON uses allowlisted
fields. It distinguishes historical records, recomputed CSV metrics and reported
GUI observations. Hashes establish file consistency, not publisher signatures
or proof of historical execution.

GUI report/CSV discovery is bounded to `gui-acceptance/` under the selected
build. Use `--gui-csv` to identify the exact existing GuiDecay result when
discovery is ambiguous. `--gui-report` selects an existing observation record;
see `--help` for its schema. Missing observations remain incomplete. Do not
invent a pass, rerun a simulation silently, change old records or weaken a check
to produce exit 0. Any historical-observation supplement must identify its
source and must not be described as a fresh independent observation.

After inspection, transfer only the three projected files into a new private
exchange directory and verify their manifest. Keep raw local diagnostics and
previous failed attempts. Cloud visibility must be checked separately from a
local copy. No cloud credentials or upload dependencies are embedded in the
collector. A separate owner-authorized handover can automate this transfer
through the existing sync client or connected Dropbox tools.

Windows synthetic tests exercise the collector's guards and extraction. The
[first native collection](../results/clean-mac-20261211/README.md) was received
on 2026-12-12: 34/34 checks, 36 input hashes, zero issues. Windows verified its
manifest and received content. This workflow does not broaden the baseline's
CLI-only, FMI/OpenIPSL, other-host or distribution claims.
