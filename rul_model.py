#Predict remaining useful life from the capacity fade curve.


import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, root_mean_squared_error

FEATURES = ['SOH', 'capacity_delta_5']
TARGET = 'RUL'

def build_features(capacity_df):
    """Add the capacity change over the last 5 cycles (negative while fading)."""
    df = capacity_df.sort_values(['batteryID', 'cycle number']).copy()
    df['capacity_delta_5'] = df['capacity'] - df.groupby('batteryID')['capacity'].shift(5)
    return df


def cross_validate(capacity_df, features=FEATURES):
    """Leave-one-cell-out validation."""
    df = build_features(capacity_df).dropna(subset=features + [TARGET])
    df = df[df[TARGET] > 0]

    metrics = []
    predictions = []
    for held_out in df['batteryID'].unique():
        train = df[df['batteryID'] != held_out]
        test = df[df['batteryID'] == held_out].copy()

        model = RandomForestRegressor(n_estimators=200, min_samples_leaf=3, random_state=0)
        model.fit(train[features], train[TARGET])
        test['predicted RUL'] = model.predict(test[features])

        metrics.append({
            'batteryID': held_out,
            'MAE_cycles': mean_absolute_error(test[TARGET], test['predicted RUL']),
            'RMSE_cycles': root_mean_squared_error(test[TARGET], test['predicted RUL']),
        })
        predictions.append(test)

    return pd.DataFrame(metrics), pd.concat(predictions, ignore_index=True)
