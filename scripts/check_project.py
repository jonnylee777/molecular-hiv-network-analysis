"""Validate notebooks and run their classification preparation on bundled data.

Run from any directory: python scripts/check_project.py
This uses the actual notebook cells, then fits two small smoke models. It does
not execute the full search, bootstrap, or overwrite the recorded results.
"""

import contextlib
import io
import os
from pathlib import Path

import nbformat
import numpy as np
from sklearn.base import clone

ROOT = Path(__file__).resolve().parents[1]


def main():
    notebooks = {}
    for path in sorted((ROOT / "src").glob("*.ipynb")):
        notebook = nbformat.read(path, as_version=4)
        nbformat.validate(notebook)
        for index, cell in enumerate(notebook.cells):
            if cell.cell_type == "code":
                compile(cell.source, f"{path.name}:cell-{index}", "exec")
                if any(output.output_type == "error" for output in cell.outputs):
                    raise ValueError(
                        f"Saved execution error in {path.name}, cell {index}"
                    )
        notebooks[path.name] = notebook
    print(f"Validated format and Python syntax for {len(notebooks)} notebooks.")

    namespace = {"__name__": "__main__"}
    captured = io.StringIO()
    previous_dir = Path.cwd()
    try:
        os.chdir(ROOT)
        with contextlib.redirect_stdout(captured):
            for index, cell in enumerate(notebooks["classification_final.ipynb"].cells):
                if cell.cell_type != "code":
                    continue
                # Stop before the original initial-training and model-search loops.
                if "initial_results = []" in cell.source:
                    break
                exec(
                    compile(cell.source, f"classification:cell-{index}", "exec"),
                    namespace,
                )
    except Exception:
        print(captured.getvalue())
        raise
    finally:
        os.chdir(previous_dir)

    expected_features = {
        "Nodes only": 1,
        "Nodes and edges": 2,
        "Basic": 14,
        "Graphlets": 8,
        "gSpan": 1584,
        "Basic & Graphlets": 22,
        "All features": 1606,
    }
    actual = {name: len(columns) for name, columns in namespace["feature_sets"].items()}
    if actual != expected_features:
        raise ValueError(f"Unexpected feature dimensions: {actual}")
    counts = [len(namespace[split]) for split in ("train", "valid", "test")]
    if counts != [32889, 4113, 4113]:
        raise ValueError(f"Unexpected classification split sizes: {counts}")
    missing = namespace["missing"]
    if (
        len(missing) != 12
        or not (missing["label"].eq(0) & missing["split"].eq("train")).all()
    ):
        raise ValueError("The original small-molecule exclusion has changed.")
    print("Passed ID, label, split, binary-feature, merge, and orbit checks.")
    print(
        f"Classification split sizes: {counts}; full feature count: {actual['All features']}."
    )

    # Exercise the actual notebook estimators with a short, deterministic fit.
    columns = namespace["feature_sets"]["Basic"]
    sample = namespace["train"].sample(n=4096, random_state=42)
    validation = namespace["valid"].iloc[:256]
    for name, estimator in namespace["models"].items():
        model = clone(estimator)
        if name == "Random Forest":
            model.set_params(n_estimators=8, max_depth=3, n_jobs=1)
        model.fit(sample[columns], sample["label"])
        probabilities = model.predict_proba(validation[columns])
        if probabilities.shape != (256, 2) or not np.isfinite(probabilities).all():
            raise ValueError(f"Invalid probability output from {name}")
        np.testing.assert_allclose(probabilities.sum(axis=1), 1)
        print(f"Passed a small fit/predict smoke check: {name}.")
    print("All project checks passed. Full experimental scores were not recomputed.")


if __name__ == "__main__":
    main()
