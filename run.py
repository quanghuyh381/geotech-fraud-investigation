import pandas as pd
from src.validate import *
from src.geo import *
from src.shared_devices import shared_devices
from src.signal import impossible_travel

def main():
    df = pd.read_csv('data/transactions.csv')
    pd.set_option("display.max_rows", None)
    pd.set_option("display.max_columns", None)
    pd.set_option("display.max_colwidth", None)
    pd.set_option("display.width", 1000)
    print('Overview of occurred transactions:\n',df)

    df = run_all_invalid(df)
    print('Validation check for data:\n',df[['txn_id', 'customer', 'latitude', 'longitude', 'ip_address', 'device_id', 'time_gmt7','invalid_latitude', 'invalid_longitude', 'invalid_ip', 'invalid_deviceid', 'invalid_date']])
    df = df[['txn_id', 'customer', 'latitude', 'longitude', 'ip_address', 'device_id', 'time_gmt7','invalid_latitude', 'invalid_longitude', 'invalid_ip', 'invalid_deviceid', 'invalid_date']]
    df.to_csv('output/validation.csv',index=False)

    shared = shared_devices()
    print('Output for devices used by more than one customer along with customer names:\n',shared)
    shared.to_csv('output/sql_output.csv',index=False)

    df = calculate_speed(df)
    print('Distance, time difference, and speed:\n',df[['txn_id', 'customer','time_gmt7','coordinates','distance','hours','speed_kmh']])
    df2 = df[['txn_id', 'customer','time_gmt7','coordinates','distance','hours','speed_kmh']]
    df2.to_csv('output/calculations.csv',index=False)

    df = impossible_travel(df)
    print('Flagged for impossible travel speed:\n',df[['txn_id', 'customer', 'time_gmt7', 'coordinates', 'distance', 'hours', 'speed_kmh', 'flagged_impossible_travel']])
    df = df[['txn_id', 'customer', 'time_gmt7', 'coordinates', 'distance', 'hours', 'speed_kmh', 'flagged_impossible_travel']]
    df.to_csv('output/flagged_impossible_speed.csv',index=False)

if __name__ == '__main__':
    main()