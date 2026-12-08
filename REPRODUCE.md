# Reproduction entry point

The original manuscript and verification files are preserved unchanged. The
original SHA256SUMS.txt is an integrity manifest for the 7 December 2026
research package, not for files added later.

## Run all original checks

Install Python 3.10+ and elan (https://github.com/leanprover/elan). From the
repository root, on Linux/macOS or Git Bash with the tools available:

```sh
bash scripts/verify.sh
```

Individual modes: integrity, python, lean. Python reproduces the recorded
JSON and executes the unit tests; Lean uses the pinned 4.19.0 toolchain.
For Windows PowerShell see [lean/README.md](lean/README.md) and
[python/README.md](python/README.md).

The [Actions page](../../actions) records clean-environment results once the
workflow has actually run. A configured workflow is not itself a passing run.
The paper source can be compiled as described in the original README.

## Upstream experiment

See [mathlib/README.md](mathlib/README.md). The upstream experiment is separate
from the original certificates and is not yet an accepted or verified
refutation of the upstream statement. No changes to the original manuscript
or its hashes are needed for this experiment.
