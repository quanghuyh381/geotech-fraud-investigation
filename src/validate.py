import pandas as pd
import ipaddress as ipa
import validators as vali
    
def latitude_invalid(df):
    return ~ df['latitude'].between(-90,90)

def longitude_invalid(df):
    return ~ df['longitude'].between(-180,180)

def ip_invalid(df):
    def ip_check(val):
        try:
            ipa.ip_address(str(val))
            return False
        except ValueError:
            return True
    return df['ip_address'].str.strip().apply(ip_check)

def deviceid_invalid(df):
    def deviceid_check(val):
        val = str(val)
        return not (bool(vali.mac_address(val)) or bool(vali.uuid(val)))
    return df['device_id'].str.strip().apply(deviceid_check)

def date_invalid(df):
    return pd.to_datetime(df['time_gmt7'], errors='coerce').isna()

def run_all_invalid(df):
    df = df.copy()
    df['invalid_latitude'] = latitude_invalid(df)
    df['invalid_longitude'] = longitude_invalid(df)
    df['invalid_ip'] = ip_invalid(df)
    df['invalid_deviceid'] = deviceid_invalid(df)
    df['invalid_date'] = date_invalid(df)
    return df
