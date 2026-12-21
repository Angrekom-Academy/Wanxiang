from pathlib import Path
import sys
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "packages/energy-expert"
sys.path[:0] = [str(PACKAGE), str(PACKAGE / "examples")]
from pvod_split_pipeline import load_station
from eneygyexpert.data import ForecastData


def station(path=PACKAGE / "dataset/PVOD/station00.csv"):
    df = load_station(path)
    df["unique_id"] = "PVOD"
    hist = tuple(c for c in df if c.startswith("lmd_"))
    future = tuple(c for c in df if c.startswith("nwp_"))
    return df, ForecastData(df, "15min", historical_covariate_cols=hist + future,
        future_covariate_cols=future, future_covariates=df[["unique_id", "ds", *future]])


def metrics(df, groups=("model", "origin")):
    err = df.y_pred - df.y
    return (df.assign(a=err.abs(), s=err**2).groupby(list(groups))
            .agg(mae=("a", "mean"), mse=("s", "mean"), n=("a", "size"))
            .assign(rmse=lambda x: np.sqrt(x.pop("mse"))).drop(columns="mse", errors="ignore").reset_index())

def plot_window(pred, origin, output):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.dates as dates
    sample = pred[pred.origin == origin]
    wide = sample.pivot(index="ds", columns="model", values="y_pred")
    actual = sample.groupby("ds").y.first()
    fig, ax = plt.subplots(figsize=(10, 4.5), layout="constrained")
    ax.fill_between(actual.index, actual, color="#e4ebf3")
    ax.plot(actual, color="#172d48", lw=2.4, label="Observed")
    for i, name in enumerate(wide):
        ax.plot(wide[name], label=name, lw=1.8, color=["#00847c","#d96024","#8156b4"][i%3],
                linestyle=["--", "-.", ":"][i%3])
    ax.set_title(f"PVOD   /   station00      •      Forecast origin  {origin:%Y-%m-%d %H:%M}", loc="left", pad=14)
    ax.set_ylabel("Power (source units)")
    ax.xaxis.set_major_locator(dates.HourLocator(byhour=range(0,24,3)))
    ax.xaxis.set_major_formatter(dates.DateFormatter("%H:%M\n%d %b"))
    ax.set_xlim(actual.index.min(), actual.index.max())
    ax.grid(axis="y", alpha=.2)
    ax.spines[["right","top"]].set_visible(False)
    ax.legend(frameon=False, loc="upper left")
    for ext in ("png","svg"):
        fig.savefig(output / ("window."+ext), dpi=300)
    plt.close(fig)
