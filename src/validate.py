import pandas as pd
import ipaddress as ipa
    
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