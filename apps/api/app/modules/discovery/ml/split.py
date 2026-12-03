import pandas as pd


class InsufficientDataError(Exception):
    pass


def time_split(df, date_col, holdout=180):
    dates = pd.to_datetime(df[date_col])
    first = dates.min()
    last = dates.max()
    if pd.isna(first) or (last - first).days < holdout * 2:
        raise InsufficientDataError(
            "The series is shorter than twice the holdout window of " + str(holdout) + " days."
        )
    cutoff = last - pd.Timedelta(days=holdout - 1)
    train = df[dates < cutoff].copy()
    test = df[dates >= cutoff].copy()
    return train, test


def time_split_share(df, date_col, share=0.2):
    ordered = df.sort_values(date_col).reset_index(drop=True)
    size = int(len(ordered) * share)
    if size < 10 or len(ordered) - size < 20:
        raise InsufficientDataError("Too few rows for a time-ordered holdout.")
    return ordered.iloc[: len(ordered) - size].copy(), ordered.iloc[len(ordered) - size :].copy()


def cutoff_date(df, date_col, holdout=180):
    last = pd.to_datetime(df[date_col]).max()
    return last - pd.Timedelta(days=holdout - 1)
