"""Shared paths and narrowly scoped compatibility helpers for the notebooks."""

import os
from contextlib import contextmanager
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
RESULTS_DIR = PROJECT_ROOT / "results"
OUTPUT_DIR = RESULTS_DIR / "generated"


def require_files(*paths):
    """Fail early with an actionable message when a feature input is missing."""
    missing = [str(path) for path in paths if not Path(path).is_file()]
    if missing:
        raise FileNotFoundError(
            "Missing feature files:\n"
            + "\n".join(missing)
            + "\nRestore the bundled results or run the extraction notebooks "
            "in the order described in README.md."
        )


@contextmanager
def trusted_ogb_loading():
    """Allow OGB's official/local dataset cache to load on newer PyTorch.

    OGB 1.3.6 uses serialized dataset objects, not weights-only checkpoints.
    Only use this scope with the official OGB download or a cache you created.
    The environment setting is restored even if loading fails.
    """
    key = "TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD"
    previous = os.environ.get(key)
    os.environ[key] = "1"
    try:
        yield
    finally:
        if previous is None:
            os.environ.pop(key, None)
        else:
            os.environ[key] = previous


@contextmanager
def legacy_gspan_pandas():
    """Support gspan-mining 0.2.3's DataFrame.append call on pandas 2.

    The upstream miner appends DataFrames when building its report. Restore
    pandas immediately after mining instead of leaving a global patch active.
    This helper is intended for sequential notebook execution.
    """
    import pandas as pd

    if hasattr(pd.DataFrame, "append"):
        yield
        return

    def append_frame(
        self, other, ignore_index=False, verify_integrity=False, sort=False
    ):
        return pd.concat(
            [self, other],
            ignore_index=ignore_index,
            verify_integrity=verify_integrity,
            sort=sort,
        )

    pd.DataFrame.append = append_frame
    try:
        yield
    finally:
        del pd.DataFrame.append
