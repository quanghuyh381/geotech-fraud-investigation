from src.geo import *

def impossible_travel(df,threshold=965):
    results = []
    df = df.copy()
    df = calculate_speed(df)
    for i in df['speed_kmh']:
        if i >= threshold:
            results.append(True)
        else:
            results.append(False)
    df['flagged_impossible_travel'] = results
    return df

