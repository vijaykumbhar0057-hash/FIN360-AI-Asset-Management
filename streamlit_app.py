"""Optional dashboard: python -m streamlit run streamlit_app.py --server.port 8514"""
from pathlib import Path
import csv,json
import streamlit as st
ROOT=Path(__file__).resolve().parent
st.set_page_config(page_title='FIN360 AI | Asset Management',layout='wide')
st.title('FIN360 AI | Asset Management & Portfolio Risk')
st.caption('28 historical monthly observations • March 2024–June 2026 • Research only')
if not (ROOT/'output/manifest.json').exists():st.error('Run START_FIN360_M3.bat first.');st.stop()
m=json.loads((ROOT/'output/manifest.json').read_text());st.metric('Validation checks',m['checks']);st.warning('Expected returns, risk-free rate, costs and stress shocks are assumptions. Fund snapshot is separate. No investment recommendation.')
view=st.sidebar.selectbox('Workspace',list(m['tables']))
with (ROOT/'output'/f'{view}.csv').open(newline='',encoding='utf8') as f:rows=list(csv.DictReader(f))
st.subheader(view.replace('_',' ').title());st.dataframe(rows,use_container_width=True);st.download_button('Download displayed CSV',(ROOT/'output'/f'{view}.csv').read_bytes(),file_name=f'{view}.csv',mime='text/csv')
if view in ('efficient_frontier','capital_allocation_line'):
    st.line_chart([{'annual_vol':float(r['annual_vol']),'expected_annual':float(r['expected_annual'])} for r in rows],x='annual_vol',y='expected_annual')
