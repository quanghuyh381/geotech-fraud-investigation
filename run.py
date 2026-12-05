import duckdb 

def shared_devices(sql_path='src/shared_devices.sql'):
    query = open(sql_path).read()
    return duckdb.sql(query).df()

print(shared_devices())