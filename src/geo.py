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

def calculate_time(df):
    df = df.copy()
    df['time_gmt7'] = pd.to_datetime(df['time_gmt7'],errors='coerce')
    df = df.sort_values(['customer','time_gmt7'])
    df['time_gmt7_lag1'] = df.groupby('customer')['time_gmt7'].shift(1)
    df['valid_time_gmt7'] = ~ date_invalid(df)
    df['valid_time_gmt7_lag'] = df.groupby('customer')['valid_time_gmt7'].shift(1)
    mask = df['valid_time_gmt7'] & df['valid_time_gmt7_lag'] & df['time_gmt7_lag1'].notna()
    df.loc[mask,'hours'] = ((df.loc[mask,'time_gmt7']) - (df.loc[mask,'time_gmt7_lag1']))/pd.Timedelta(hours=1)
    return df

def calculate_speed(df):
    df = df.copy()
    df = calculate_time(df)
    df = calculate_distances(df)
    df['speed_kmh)'] = df['distance']/df['hours']
    return df