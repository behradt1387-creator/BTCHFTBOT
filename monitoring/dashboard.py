from __future__ import annotations
import sqlite3, pandas as pd, streamlit as st
st.set_page_config(page_title='BTC HFT Monitor',layout='wide')
st.title('BTC Microstructure Bot')
db_path=st.sidebar.text_input('DB path','data/btc_hft.db')
try:
    con=sqlite3.connect(db_path)
    ev=pd.read_sql_query('select * from events order by ts_ms desc limit 5000',con)
    err=pd.read_sql_query('select * from errors order by ts_ms desc limit 100',con)
    st.metric('Events',len(ev)); st.metric('Errors',len(err)); st.dataframe(err,use_container_width=True); st.dataframe(ev.head(100),use_container_width=True)
except Exception as e: st.error(str(e))
