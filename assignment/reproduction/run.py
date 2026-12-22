from assignment.common.pvod import ROOT, station
from eneygyexpert.pipeline import train_validation_test
from eneygyexpert.rolling_models import create_model
from eneygyexpert.rolling_models.report import save_pipeline_result

OUT = ROOT / "outputs/reproduction"
NAMES = ("SeasonalNaive", "AutoRidge")


def main():
    frame, data = station()
    models = [create_model(NAMES[0], h=96, season_length=96),
              create_model(NAMES[1], h=96, season_length=96, context_length=672, num_samples=3)]
    result = train_validation_test(data, models, h=96, step_size=96, seasonality=96, top_k=2)
    save_pipeline_result(result, OUT)
    print(result.boundaries, result.inner_n_windows, result.leaderboard, sep="\n")
    for name in NAMES:
        print(result.test_results[name].summary.to_string(index=False))


if __name__ == "__main__":
    main()
