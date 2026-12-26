from pathlib import Path
import sqlite3
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
ROOT = Path(__file__).resolve().parent

def generate(n=2400):
    rng = np.random.default_rng(42)
    machines = rng.choice(['M01','M02','M03'], n)
    temp = rng.normal(180, 5, n)
    pressure = rng.normal(2.5, .2, n)
    defects = rng.random(n) < np.clip(.025 + .025 * abs(temp-180)/5 + .04*(machines=='M03'),0,1)
    df = pd.DataFrame({'event_id':range(n), 'timestamp':pd.date_range('2026-01-01', periods=n, freq='15min'), 'machine':machines, 'temperature_c':temp, 'pressure_bar':pressure, 'defect':defects.astype(int)})
    df.loc[0:29,'temperature_c'] = np.nan
    df.loc[30:39,'pressure_bar'] = -1
    return pd.concat([df,df.iloc[40:60]],ignore_index=True)

def clean(raw):
    unique = raw.drop_duplicates('event_id', keep='first').copy()
    valid = (unique.temperature_c.between(150,210) & unique.pressure_bar.between(1,4) & unique.machine.isin(['M01','M02','M03']) & unique.defect.isin([0,1]) & pd.to_datetime(unique.timestamp,errors='coerce').notna())
    accepted = unique.loc[valid].copy()
    rejected = unique.loc[~valid].copy()
    rejected['reason'] = 'Missing or invalid measurement/category/time'
    duplicates = raw.loc[raw.duplicated('event_id')].copy()
    duplicates['reason'] = 'Duplicate event ID'
    return accepted, pd.concat([rejected,duplicates],ignore_index=True)

def run():
    data=ROOT/'data'; out=ROOT/'outputs'
    data.mkdir(exist_ok=True); out.mkdir(exist_ok=True)
    generate().to_csv(data/'raw_events.csv',index=False)
    raw=pd.read_csv(data/'raw_events.csv')
    good,bad=clean(raw)
    bad.to_csv(out/'quarantine.csv',index=False)
    with sqlite3.connect(out/'manufacturing.db') as conn:
        conn.execute('DROP TABLE IF EXISTS events')
        conn.execute('CREATE TABLE events (event_id INTEGER PRIMARY KEY, timestamp TEXT NOT NULL, machine TEXT NOT NULL, temperature_c REAL NOT NULL, pressure_bar REAL NOT NULL, defect INTEGER CHECK(defect IN (0,1)))')
        good.to_sql('events',conn,if_exists='append',index=False)
        summary=pd.read_sql_query((ROOT/'analysis.sql').read_text(),conn)
    summary.to_csv(out/'machine_kpis.csv',index=False)
    audit=pd.DataFrame([{'raw':len(raw),'accepted':len(good),'quarantined':len(bad)}]); audit.to_csv(out/'audit.csv',index=False)
    assert len(raw)==len(good)+len(bad)
    ax=summary.plot.bar(x='machine',y='defect_rate_pct',legend=False,title='Synthetic manufacturing defect rate'); ax.set_ylabel('Defects (%)'); plt.tight_layout(); plt.savefig(out/'defect_rates.png',dpi=150); plt.close()
    print(audit.to_string(index=False)); print(summary.to_string(index=False))

if __name__=='__main__': run()
