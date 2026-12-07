import os
import shutil
import tempfile

from app.modules.discovery.ml.evaluation import ModelOutcome
from app.modules.discovery.ml.features import category_features, numeric_features

LABEL = "AutoGluon Tabular"
DEFAULT_SECONDS = 300


def time_budget():
    value = os.getenv("DISCOVERY_AUTOGLUON_SECONDS", str(DEFAULT_SECONDS))
    try:
        return max(10, int(value))
    except ValueError:
        return DEFAULT_SECONDS


def run_autogluon(train, test, seconds=None, seed=1446):
    try:
        from autogluon.tabular import TabularPredictor
    except ImportError:
        return ModelOutcome(
            "autogluon", LABEL, note="AutoGluon was skipped because the ml extra is not installed."
        )
    columns = numeric_features(train) + category_features(train)
    folder = tempfile.mkdtemp(prefix="talia_autogluon_")
    try:
        predictor = TabularPredictor(
            label="target",
            problem_type="regression",
            eval_metric="mean_absolute_error",
            path=folder,
            verbosity=0,
        )
        predictor.fit(
            train[columns + ["target"]],
            time_limit=seconds or time_budget(),
            presets="medium_quality",
            excluded_model_types=["NN_TORCH", "FASTAI", "KNN"],
            ag_args_fit={"random_seed": seed},
        )
        predictions = predictor.predict(test[columns]).to_numpy(dtype=float)
    except Exception as error:
        return ModelOutcome(
            "autogluon", LABEL, note="AutoGluon failed to train and was excluded: " + str(error)[:160]
        )
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    return ModelOutcome("autogluon", LABEL, predictions=predictions)
