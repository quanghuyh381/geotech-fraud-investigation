import pandas as pd
    
def latitude_invalid(df):
    return ~ df['latitude'].between(-90,90)

def longitude_invalid(df):
    return ~ df['longitude'].between(-180,180)