import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.model_selection import GridSearchCV, TimeSeriesSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler

from app.modules.discovery.ml.evaluation import ModelOutcome
from app.modules.discovery.ml.features import category_features, is_season_frame, numeric_features

SEED = 1446
LABELS = {
    "naive_seasonal": "Naive seasonal (same Hijri day last year)",
    "linear_regression": "Linear regression (ridge)",
    "gradient_boosting": "Gradient boosting (HistGradientBoosting)",
    "xgboost": "XGBoost",
}


def one_hot_preprocessor(numeric, categories):
    numeric_steps = Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler())])
    return ColumnTransformer(
        [
            ("num", numeric_steps, numeric),
            ("cat", OneHotEncoder(handle_unknown="ignore"), categories),
        ]
    )


def ordinal_preprocessor(numeric, categories):
    encoder = OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1)
    return ColumnTransformer([("cat", encoder, categories), ("num", "passthrough", numeric)])


def tune(pipeline, grid, train_x, train_y, scoring):
    search = GridSearchCV(pipeline, grid, cv=TimeSeriesSplit(n_splits=3), scoring=scoring, n_jobs=1)
    search.fit(train_x, train_y)
    return search.best_estimator_


def safe_run(key, label, train_function):
    try:
        predictions = train_function()
    except ImportError as error:
        return ModelOutcome(
            key, label, note=label + " was skipped because a package is missing: " + str(error)
        )
    except Exception as error:
        return ModelOutcome(key, label, note=label + " failed to train and was excluded: " + str(error)[:160])
    return ModelOutcome(key, label, predictions=np.asarray(predictions, dtype=float))


def naive_seasonal(test):
    return ModelOutcome(
        "naive_seasonal",
        LABELS["naive_seasonal"],
        predictions=test["same_hijri_day_last_year"].to_numpy(dtype=float),
    )


def linear_regression(train, test, seed=SEED):
    numeric = numeric_features(train)
    categories = category_features(train)
    season = is_season_frame(train)

    def train_and_predict():
        pipeline = Pipeline(
            [
                ("prep", one_hot_preprocessor(numeric, categories)),
                ("model", Ridge(alpha=1.0, random_state=seed)),
            ]
        )
        if season:
            pipeline.fit(train[numeric + categories], np.log1p(train["target"]))
            return np.expm1(pipeline.predict(test[numeric + categories]))
        pipeline.fit(train[numeric + categories], train["target"])
        return pipeline.predict(test[numeric + categories])

    return safe_run("linear_regression", LABELS["linear_regression"], train_and_predict)


def gradient_boosting(train, test, seed=SEED):
    numeric = numeric_features(train)
    categories = category_features(train)

    def train_and_predict():
        positions = list(range(len(categories)))
        model = HistGradientBoostingRegressor(max_iter=300, categorical_features=positions, random_state=seed)
        pipeline = Pipeline(
            [("prep", ordinal_preprocessor(numeric, categories)), ("model", model)]
        )
        grid = {"model__learning_rate": [0.05, 0.1], "model__max_leaf_nodes": [15, 31]}
        best = tune(
            pipeline,
            grid,
            train[numeric + categories],
            train["target"],
            "neg_mean_absolute_error",
        )
        return best.predict(test[numeric + categories])

    return safe_run("gradient_boosting", LABELS["gradient_boosting"], train_and_predict)


def xgboost_model(train, test, seed=SEED):
    numeric = numeric_features(train)
    categories = category_features(train)

    def train_and_predict():
        from xgboost import XGBRegressor

        model = XGBRegressor(
            n_estimators=300,
            subsample=0.9,
            colsample_bytree=0.9,
            tree_method="hist",
            random_state=seed,
            n_jobs=2,
        )
        pipeline = Pipeline(
            [("prep", one_hot_preprocessor(numeric, categories)), ("model", model)]
        )
        grid = {"model__max_depth": [4, 6], "model__learning_rate": [0.05, 0.1]}
        best = tune(
            pipeline,
            grid,
            train[numeric + categories],
            train["target"],
            "neg_mean_absolute_error",
        )
        return best.predict(test[numeric + categories])

    return safe_run("xgboost", LABELS["xgboost"], train_and_predict)


def run_baselines(train, test, models=None, seed=SEED):
    wanted = models or ["naive_seasonal", "linear_regression", "gradient_boosting", "xgboost"]
    outcomes = [naive_seasonal(test)]
    if "linear_regression" in wanted:
        outcomes.append(linear_regression(train, test, seed))
    if "gradient_boosting" in wanted:
        outcomes.append(gradient_boosting(train, test, seed))
    if "xgboost" in wanted:
        outcomes.append(xgboost_model(train, test, seed))
    return outcomes


def majority_class(train, test, target):
    counts = train[target].value_counts()
    majority = counts.index[0]
    predictions = [majority] * len(test)
    return ModelOutcome(
        "rule_based",
        "Majority class (always predict " + str(majority) + ")",
        predictions=predictions,
        metric="F1",
    )


def classification_run(key, label, build, train, test, numeric, categories, target):
    try:
        pipeline = build()
        pipeline.fit(train[numeric + categories], train[target])
        predictions = list(pipeline.predict(test[numeric + categories]))
    except ImportError as error:
        return ModelOutcome(
            key, label, note=label + " was skipped because a package is missing: " + str(error), metric="F1"
        )
    except Exception as error:
        return ModelOutcome(
            key, label, note=label + " failed to train and was excluded: " + str(error)[:160], metric="F1"
        )
    return ModelOutcome(key, label, predictions=predictions, metric="F1")


def run_classification_baselines(train, test, numeric, categories, target, seed=SEED):
    outcomes = [majority_class(train, test, target)]

    def logistic():
        model = LogisticRegression(max_iter=1000, class_weight="balanced", random_state=seed)
        return Pipeline([("prep", one_hot_preprocessor(numeric, categories)), ("model", model)])

    def boosting():
        model = HistGradientBoostingClassifier(max_iter=200, random_state=seed)
        return Pipeline([("prep", one_hot_preprocessor(numeric, categories)), ("model", model)])

    outcomes.append(
        classification_run(
            "linear_regression", "Logistic regression", logistic, train, test, numeric, categories, target
        )
    )
    outcomes.append(
        classification_run(
            "gradient_boosting",
            "Gradient boosting classifier",
            boosting,
            train,
            test,
            numeric,
            categories,
            target,
        )
    )
    return outcomes
