"""Compare the shared baselines against a separately supplied phase-one CSV."""
import sys
from pathlib import Path
import pandas as pd
import numpy as np

def read(path):
    frame = pd.read_csv(path)
    keep = frame.model.isin(["SeasonalNaive", "AutoRidge"])
    result = frame[keep].set_index(["model", "origin", "lead", "ds"]).sort_index()
    assert result.index.is_unique and len(result) == 6144
    return result[["y", "y_pred"]]

if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2] / "outputs"
    ref = read(sys.argv[1] if len(sys.argv) > 1 else
               root / "reproduction/test_comparison_forecasts.csv")
    for folder in ["archive", "rerun"]:
        path = root / "comparison" / folder / "test_comparison_forecasts.csv"
        if path.exists():
            data = read(path)
            assert ref.index.equals(data.index)
            print(folder, (data-ref).abs().max())
            np.testing.assert_allclose(data, ref, atol=1e-8, rtol=1e-8)
