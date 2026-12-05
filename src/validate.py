import pandas as pd
import numpy as np
df = pd.read_csv('transactions.csv')
    
def latitude_invalid(df):
    return ~ df['latitude'].between(-90,90)