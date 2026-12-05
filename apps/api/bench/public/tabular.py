import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import mean_squared_error, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

SEED = 1446
VALIDATION_SHARE = 0.2


def is_code_column(series):
    values = series.dropna().astype(str)
    if len(values) == 0:
        return False
    lengths = values.str.len()
    return lengths.nunique() == 1 and int(lengths.iloc[0]) <= 20 and values.nunique() > 50


def build_features(frame, skip):
    features = pd.DataFrame(index=frame.index)
    for column in frame.columns:
        if column in skip:
            continue
        series = frame[column]
        if pd.api.types.is_numeric_dtype(series):
            features[column] = series.astype(float)
        elif is_code_column(series):
            text = series.fillna("").astype(str)
            width = int(text.str.len().max())
            for position in range(width):
                features[column + "_char" + str(position)] = text.str[position].map(
                    lambda char: ord(char) if char else -1
                )
            features[column + "_unique"] = text.map(lambda value: len(set(value)))
        else:
            features[column] = series.astype("category").cat.codes.astype(float)
    return features.fillna(-1)


def rmsle(truth, predicted):
    predicted = np.clip(predicted, 0, None)
    return float(np.sqrt(mean_squared_error(np.log1p(truth), np.log1p(predicted))))


def binary_models():
    from xgboost import XGBClassifier

    return {
        "baseline": None,
        "logistic": make_pipeline(StandardScaler(), LogisticRegression(max_iter=500)),
        "gradient_boosting": HistGradientBoostingClassifier(
            max_iter=400, learning_rate=0.1, random_state=SEED
        ),
        "xgboost": XGBClassifier(
            n_estimators=600,
            learning_rate=0.08,
            max_depth=8,
            subsample=0.9,
            colsample_bytree=0.8,
            tree_method="hist",
            random_state=SEED,
            n_jobs=-1,
        ),
    }


def regression_models():
    from xgboost import XGBRegressor

    return {
        "baseline": None,
        "ridge": make_pipeline(StandardScaler(), Ridge(alpha=1.0)),
        "gradient_boosting": HistGradientBoostingRegressor(
            max_iter=400, learning_rate=0.05, random_state=SEED
        ),
        "xgboost": XGBRegressor(
            n_estimators=600,
            learning_rate=0.03,
            max_depth=5,
            subsample=0.9,
            colsample_bytree=0.8,
            tree_method="hist",
            random_state=SEED,
            n_jobs=-1,
        ),
    }


def fit_binary(model, features, target):
    if model is None:
        return float(target.mean())
    model.fit(features, target)
    return model


def predict_binary(model, features):
    if isinstance(model, float):
        return np.full(len(features), model)
    return model.predict_proba(features)[:, 1]


def fit_regression(model, features, target):
    log_target = np.log1p(np.clip(target, 0, None))
    if model is None:
        return float(log_target.mean())
    model.fit(features, log_target)
    return model


def predict_regression(model, features):
    if isinstance(model, float):
        values = np.full(len(features), model)
    else:
        values = model.predict(features)
    return np.clip(np.expm1(values), 0, None)


def compare_binary(features, target):
    train_x, valid_x, train_y, valid_y = train_test_split(
        features, target, test_size=VALIDATION_SHARE, random_state=SEED, stratify=target
    )
    scores = {}
    for name, model in binary_models().items():
        fitted = fit_binary(model, train_x, train_y)
        scores[name] = round(float(roc_auc_score(valid_y, predict_binary(fitted, valid_x))), 5)
    best = max(scores, key=lambda name: scores[name])
    return scores, best


def compare_regression(features, targets):
    train_x, valid_x, train_y, valid_y = train_test_split(
        features, targets, test_size=VALIDATION_SHARE, random_state=SEED
    )
    scores = {}
    for name in regression_models():
        errors = []
        for column in targets.columns:
            model = regression_models()[name]
            fitted = fit_regression(model, train_x, train_y[column])
            errors.append(rmsle(valid_y[column], predict_regression(fitted, valid_x)))
        scores[name] = round(float(np.mean(errors)), 5)
    best = min(scores, key=lambda name: scores[name])
    return scores, best


def solve(spec, train, test):
    skip = [spec["id_column"]] + spec["targets"]
    train_x = build_features(train, skip)
    test_x = build_features(test, skip)[train_x.columns]
    submission = pd.DataFrame({spec["id_column"]: test[spec["id_column"]].to_numpy()})
    if spec["task"] == "binary":
        target = train[spec["targets"][0]]
        scores, best = compare_binary(train_x, target)
        fitted = fit_binary(binary_models()[best], train_x, target)
        submission[spec["targets"][0]] = predict_binary(fitted, test_x)
    else:
        targets = train[spec["targets"]]
        scores, best = compare_regression(train_x, targets)
        for column in spec["targets"]:
            fitted = fit_regression(regression_models()[best], train_x, targets[column])
            submission[column] = predict_regression(fitted, test_x)
    return submission, {
        "validationMetric": spec["metric"],
        "lowerIsBetter": spec["task"] != "binary",
        "validationScores": scores,
        "chosenModel": best,
        "features": int(train_x.shape[1]),
        "trainRows": int(len(train)),
        "testRows": int(len(test)),
    }
