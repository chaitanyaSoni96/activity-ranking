import pandas as pd
m=pd.read_csv('data/mel_daily.csv',sep=';',encoding='utf-8-sig');print(m.sensing_date.min(),m.sensing_date.max(),m.location_id.nunique());s=pd.read_csv('data/mel_sensors.csv',sep=';',encoding='utf-8-sig');print('; '.join(f"{a}={b}" for a,b in zip(s.location_id,s.sensor_description)))
