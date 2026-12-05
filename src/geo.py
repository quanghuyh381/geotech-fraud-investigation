from haversine import haversine_vector
from src.validate import *

def calculate_distances(df):
    df = df.copy()
    df['coordinates'] = list(zip(df['latitude'],df['longitude']))
    df = df.sort_values(['customer','time_gmt7'])
    df['coordinates_lag1'] = df.groupby('customer')['coordinates'].shift(1)
    df['valid_coordinate'] = ~(latitude_invalid(df) | longitude_invalid(df))
    df['valid_lag'] = df.groupby('customer')['valid_coordinate'].shift(1)
    mask = df['valid_coordinate'] & df['valid_lag'] & df['coordinates_lag1'].notna()
    df.loc[mask,'distance'] = haversine_vector(df.loc[mask,'coordinates'].tolist(),df.loc[mask,'coordinates_lag1'].tolist())
    return df