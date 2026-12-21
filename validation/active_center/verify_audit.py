"""Reproduce the active-center, residual-symmetry and delayed-receiver checks."""
from pathlib import Path
import sys

# Load the shared ternary engine and cell verifiers from this repository.
sys.path.insert(1, str(Path(__file__).resolve().parents[2]))

import cascade_probe
import check_interfaces
import spectrum_probe
import triplet_probe

if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O so that all audit assertions execute.')
    triplet_probe.check()
    cascade_probe.check()
    check_interfaces.audit()
    spectrum_probe.audit()
    print('All checks passed.')
