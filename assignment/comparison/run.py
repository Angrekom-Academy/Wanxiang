"""PVOD rolling comparison. Run from the repository root."""
import random
import sys
from pathlib import Path
import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parents[2] / "outputs/comparison"
MODELS = ["SeasonalNaive", "AutoRidge", "AutoRandomForest"]


def forest_space(trial):
    """固定 CPU 搜索预算，三组参数均在训练区间内部比较。"""
    return {
        "n_estimators": trial.suggest_categorical("n_estimators", [80, 160]),
        "max_depth": trial.suggest_categorical("max_depth", [4, 6, 8]),
        "min_samples_leaf": trial.suggest_categorical("min_samples_leaf", [4, 12]),
        "max_features": trial.suggest_categorical("max_features", [0.6, 1.0]),
        "criterion": "squared_error", "random_state": 20261220, "n_jobs": 1,
    }

def train():
    from assignment.common.pvod import station
    from eneygyexpert.pipeline import train_validation_test
    from eneygyexpert.rolling_models import create_model
    from eneygyexpert.rolling_models.report import save_pipeline_result
    from threadpoolctl import threadpool_limits
    random.seed(20261220)
    np.random.seed(20261220)
    frame, data = station()
    models = [create_model(name, h=96, season_length=96,
              **({} if i == 0 else dict(context_length=672, num_samples=3)))
              for i, name in enumerate(MODELS)]
    from mlforecast.auto import AutoRandomForest
    models[2].auto_model = AutoRandomForest(config=forest_space)
    OUT.mkdir(parents=True, exist_ok=True)
    with threadpool_limits(2):
        result = train_validation_test(data, models, h=96, step_size=96,
                                       seasonality=96, top_k=3, min_train_size=8000)
    save_pipeline_result(result, OUT)
    print(result.boundaries, result.inner_n_windows)
    frame[["ds", "lmd_totalirrad", "nwp_globalirrad", "y"]].tail(3264).to_csv(
        OUT / "weather.csv", index=False)


def analyze():
    from assignment.common.pvod import metrics
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    f = pd.read_csv(OUT / "test_comparison_forecasts.csv", parse_dates=["ds", "origin"])
    f = f[f.model.isin(MODELS)]
    w = pd.read_csv(OUT / "weather.csv", parse_dates=["ds"]).set_index("ds")
    w["previous"] = w.lmd_totalirrad.shift(freq="24h")
    w["prior_power"] = w.y.shift(freq="24h")
    z = f.pivot(index="ds", columns="model", values="y_pred")[MODELS].join(w)
    z["origin"] = f.drop_duplicates("ds").set_index("ds").origin
    assert len(z) == 3072 and len(f) == 9216
    assert z.index.equals(pd.date_range("2019-05-11 17:45", periods=3072, freq="15min"))
    assert z.notna().all().all() and z.groupby("origin").size().eq(96).all()
    assert (f.ds == f.origin + pd.to_timedelta(f.lead * 15, unit="min")).all()
    np.testing.assert_allclose(f.y, w.loc[f.ds, "y"])
    z["change"] = (z.lmd_totalirrad - z.previous).abs()
    d = z.groupby("origin").change.mean().to_frame()
    lo, hi = d.change.quantile([1/3, 2/3])
    d["scene"] = pd.cut(d.change, [-np.inf, lo, hi, np.inf],
                        labels=["stable", "middle", "abrupt"])
    f = f.join(d.scene.astype(str), on="origin")
    scores = pd.concat([metrics(g, ("scene", "model")) for g in
                        [f, f.assign(scene="all")]], ignore_index=True)
    official = pd.read_csv(OUT / "test_comparison_scores.csv").set_index("model")
    for key in ["mae", "rmse"]:
        np.testing.assert_allclose(scores.query("scene == 'all'").set_index("model").loc[MODELS, key],
                                   official.loc[MODELS, key])
    scores.to_csv(OUT / "scores.csv", index=False)
    d = d.join(metrics(f).pivot(index="origin", columns="model", values="mae"))
    d["avg"] = d[MODELS].mean(axis=1)
    d.to_csv(OUT / "windows.csv")
    case = z[z.origin == d.avg.idxmax()].copy()
    case.to_csv(OUT / "case.csv")
    print(scores, lo, hi, d.loc[d.avg.idxmax()], sep="\n")
    print("rho1 rho96", z.y.autocorr(), z.y.autocorr(96))
    print(d.groupby("scene", observed=True).change.agg(["size", "mean"]))
    print(case.loc[(case.y-case.prior_power).abs().idxmax()])
    colors = ["#cf641d", "#167891", "#8053ad"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    for ax, key in zip(axes, ["mae", "rmse"]):
        table = scores.pivot(index="scene", columns="model", values=key)
        table.loc[["stable", "middle", "abrupt"], MODELS].plot.bar(
            ax=ax, color=colors, rot=0, legend=False)
        ax.set(xlabel="", ylabel=key.upper() + "")
    axes[0].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / "comparison.png", dpi=170)
    fig, axes = plt.subplots(3, 1, figsize=(11, 8), sharex=True)
    x = np.arange(96)
    axes[0].plot(x, case.y, color="black", label="Observed", lw=2)
    for name, color in zip(MODELS, colors):
        axes[0].plot(x, case[name], label=name, color=color)
        axes[1].plot(x, case[name]-case.y, label=name, color=color)
    axes[1].axhline(0, color="gray", lw=.7)
    for key in ["previous", "lmd_totalirrad", "nwp_globalirrad"]:
        axes[2].plot(x, case[key], label=key)
    for ax, label in zip(axes, ["Power", "Forecast minus actual", "Irradiance"]):
        ax.set_ylabel(label)
        ax.grid(alpha=.2)
        ax.legend(ncol=4, fontsize=8)
    axes[2].set_xticks(x[::12], case.index[::12].strftime("%m-%d\n%H:%M"))
    fig.suptitle(f"Highest mean MAE | origin {case.origin.iloc[0]}")
    fig.tight_layout()
    fig.savefig(OUT / "case.png", dpi=170)
    fig, ax = plt.subplots(figsize=(8, 4))
    for name, color in zip(MODELS, colors):
        ax.scatter(d.change, d[name], label=name, color=color)
    for q in [lo, hi]:
        ax.axvline(q, color="gray", ls="--")
    ax.set(xlabel="Mean absolute day-to-day irradiance change", ylabel="Window MAE")
    ax.legend()
    fig.tight_layout()
    fig.savefig(OUT / "errors.png", dpi=170)


if __name__ == "__main__":
    if "--replay" in sys.argv:
        OUT = OUT / "archive"
    else:
        OUT = OUT / "rerun"
        train()
    analyze()


