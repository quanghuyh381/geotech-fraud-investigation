from src.validate import *
import pandas as pd

def test_latitude():
    df = pd.DataFrame({'latitude':[80,60,-95,100,87]})
    assert latitude_invalid(df).tolist() == [False,False,True,True,False]

def test_longitude():
    df = pd.DataFrame({'longitude':[180,160,-195,100,187]})
    assert longitude_invalid(df).tolist() == [False,False,True,False,True]

def test_ip():
    df = pd.DataFrame({'ip_address': ['118.69.35.205', '156.33.341.9', '1.2.3', 'abc', ' 118.69.35.205 ', '13.32.32.0/24', None]})
    assert ip_invalid(df).tolist() == [False, True, True, True, False, True, True]


def test_deviceid():
    df = pd.DataFrame({'device_id': ['F4:5C:89:A3:03:A7', 'BE084451-3CC0-46FB-8CCE-F29D2C48B68D', 'F4:5C:89:A3:03', 'BE084451-3CC0-46FB-8CCE', 'hello', None]})
    assert deviceid_invalid(df).tolist() == [False, False, True, True, True, True]


def test_date():
    df = pd.DataFrame({'time_gmt7': ['2020-09-02 18:43', '2020-02-29 10:00', '2020-13-01 10:00', '2020-09-31 10:00', '2020-09-02 25:00', '09/02/2020 18:43', None]})
    assert date_invalid(df).tolist() == [False, False, True, True, True, True, True]

