"""Recompute errors and check the time axis independently of pipeline summaries."""
import numpy as np
import pandas as pd
from assignment.common.pvod import metrics, plot_window, station
from assignment.reproduction.run import OUT, NAMES


def verify():
    frame, data = station()
    y = frame.set_index("ds").y
    assert len(y) == 15802 and y.index.is_unique
    for phase, start, end in [("validation", 9481, 12641), ("test", 12641, len(y))]:
        def read(name):
            return pd.read_csv(OUT / name, parse_dates=["ds", "origin"])
        if phase == "validation":
            df = pd.concat([read(f"validation_{m}.csv") for m in NAMES])
            scores = pd.read_csv(OUT / "validation_scores.csv")
        else:
            df = read("test_comparison_forecasts.csv")
            df = df[df.model.isin(NAMES)]
            scores = pd.read_csv(OUT / "test_comparison_scores.csv")
        if phase == "validation":
            ranking = scores.sort_values(["mae", "model"]).copy()
            ranking.insert(0, "rank", range(1, len(ranking)+1))
            ranking.to_csv(OUT / "validation_ranking.csv", index=False)
        for m in NAMES:
            rows = df[df.model == m].sort_values("ds")
            assert pd.DatetimeIndex(rows.ds).equals(y.index[start:start+(end-start)//96*96])
            assert (rows.lead.to_numpy() == np.tile(np.arange(1,97), len(rows)//96)).all()
            assert (rows.ds == rows.origin + pd.to_timedelta(rows.lead*15, unit="min")).all()
            np.testing.assert_allclose(rows.y, y.loc[rows.ds])
            if m == "SeasonalNaive":
                np.testing.assert_allclose(rows.y_pred, y.loc[rows.ds - pd.Timedelta("24h")])
            measured = metrics(rows, ["model"])
            for col in ["mae", "rmse"]:
                np.testing.assert_allclose(measured[col], scores.loc[scores.model == m, col])
        for origin in df.origin.unique():
            w = data.window(pd.Timestamp(origin), 96).model_input()
            assert w.history.ds.max() == origin and w.future_covariates.ds.min() > origin
            assert "y" not in w.future_covariates
        windows = metrics(df)
        windows.to_csv(OUT / f"{phase}_windows.csv", index=False)
    avg = windows.groupby("origin").mae.mean()
    chosen = (avg - avg.median()).abs().idxmin()
    df[df.origin == chosen].to_csv(OUT / "window.csv", index=False)
    plot_window(df, chosen, OUT)
    print("Checks passed", windows[windows.origin == chosen].to_string(index=False))


if __name__ == "__main__":
    verify()

