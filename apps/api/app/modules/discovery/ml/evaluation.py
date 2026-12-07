import numpy as np
from sklearn.metrics import f1_score, mean_absolute_error

from app.modules.discovery.schemas import ModelEvaluation


class ModelOutcome:
    def __init__(self, key, label, predictions=None, note=None, metric="MAE"):
        self.key = key
        self.label = label
        self.predictions = predictions
        self.note = note
        self.metric = metric

    def succeeded(self):
        return self.predictions is not None


def mae(y, yhat):
    return float(mean_absolute_error(np.asarray(y, dtype=float), np.asarray(yhat, dtype=float)))


def mape(y, yhat):
    actual = np.asarray(y, dtype=float)
    predicted = np.asarray(yhat, dtype=float)
    keep = actual != 0
    skipped = int(len(actual) - keep.sum())
    if keep.sum() == 0:
        return None, skipped
    value = float(np.mean(np.abs((actual[keep] - predicted[keep]) / actual[keep])) * 100)
    return value, skipped


def f1(y, yhat, positive):
    labels = set(list(y)) | set(list(yhat))
    if len(labels) <= 2:
        return float(f1_score(list(y), list(yhat), pos_label=positive, zero_division=0))
    return float(f1_score(list(y), list(yhat), average="macro", zero_division=0))


def rounded(value):
    return round(float(value), 2)


def regression_evaluations(outcomes, y_test, naive_key="naive_seasonal"):
    scores = {}
    for outcome in outcomes:
        if outcome.succeeded():
            mape_value, skipped = mape(y_test, outcome.predictions)
            scores[outcome.key] = {
                "mae": mae(y_test, outcome.predictions),
                "mape": mape_value,
                "skipped": skipped,
            }
    naive = scores.get(naive_key)
    evaluations = []
    for outcome in outcomes:
        if outcome.key not in scores:
            continue
        score = scores[outcome.key]
        delta_mae = None
        delta_mape = None
        if naive is not None and outcome.key != naive_key:
            delta_mae = rounded(score["mae"] - naive["mae"])
            if score["mape"] is not None and naive["mape"] is not None:
                delta_mape = rounded(score["mape"] - naive["mape"])
        evaluations.append(
            ModelEvaluation(
                model=outcome.key,
                label=outcome.label,
                metric="MAE",
                value=rounded(score["mae"]),
                delta_vs_naive=delta_mae,
                illustrative=False,
            )
        )
        if score["mape"] is not None:
            evaluations.append(
                ModelEvaluation(
                    model=outcome.key,
                    label=outcome.label,
                    metric="MAPE",
                    value=rounded(score["mape"]),
                    delta_vs_naive=delta_mape,
                    illustrative=False,
                )
            )
    return evaluations


def classification_evaluations(outcomes, y_test, positive, naive_key="rule_based"):
    scores = {}
    for outcome in outcomes:
        if outcome.succeeded():
            scores[outcome.key] = f1(y_test, outcome.predictions, positive)
    naive = scores.get(naive_key)
    evaluations = []
    for outcome in outcomes:
        if outcome.key not in scores:
            continue
        delta = None
        if naive is not None and outcome.key != naive_key:
            delta = rounded(scores[outcome.key] - naive)
        evaluations.append(
            ModelEvaluation(
                model=outcome.key,
                label=outcome.label,
                metric="F1",
                value=rounded(scores[outcome.key]),
                delta_vs_naive=delta,
                illustrative=False,
            )
        )
    return evaluations


def select_best(evals, metric="MAE"):
    best = None
    for item in evals:
        if item.metric != metric:
            continue
        if best is None:
            best = item
        elif metric == "F1" and item.value > best.value:
            best = item
        elif metric != "F1" and item.value < best.value:
            best = item
    return best


def find(evals, model, metric):
    for item in evals:
        if item.model == model and item.metric == metric:
            return item
    return None
