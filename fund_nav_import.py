"""Optional monthly fund history supplied by the user; no invented NAV series.
Input columns: month_end,nav_inr,benchmark_tri,market_price_inr,source_url.
Use consistent growth NAV and matched last trading day. market_price_inr may be blank.
"""
from pathlib import Path
import argparse,csv,math,statistics as st,calendar,datetime,json
from urllib.parse import urlparse

def analyse(path):
    with Path(path).open(newline='',encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
    if len(rows)<3:raise ValueError('At least three consecutive month-end observations are required')
    dates=[];nav=[];bench=[];premium=[]
    for r in rows:
        d=datetime.date.fromisoformat(r['month_end']);
        if d.day!=calendar.monthrange(d.year,d.month)[1]:raise ValueError('Use calendar month-end labels and last available trading-day levels')
        if dates and d.year*12+d.month!=dates[-1].year*12+dates[-1].month+1:raise ValueError('Monthly series must be consecutive, sorted and unique')
        dates.append(d);n=float(r['nav_inr']);b=float(r['benchmark_tri']);
        if not (math.isfinite(n) and math.isfinite(b) and n>0 and b>0):raise ValueError('NAV and TRI must be finite and positive')
        u=urlparse(r['source_url']);
        if u.scheme!='https' or not u.netloc:raise ValueError('Provide an HTTPS source URL for each row')
        nav.append(n);bench.append(b)
        if r.get('market_price_inr','').strip():
            px=float(r['market_price_inr']);
            if not math.isfinite(px) or px<=0:raise ValueError('Invalid market price')
            premium.append(px/n-1)
    ret=[nav[i]/nav[i-1]-1 for i in range(1,len(nav))];br=[bench[i]/bench[i-1]-1 for i in range(1,len(bench))];act=[x-y for x,y in zip(ret,br)];n=len(ret);te=st.stdev(act)*math.sqrt(12);fc=(nav[-1]/nav[0])**(12/n)-1;bc=(bench[-1]/bench[0])**(12/n)-1
    return dict(start=str(dates[0]),end=str(dates[-1]),monthly_returns=n,fund_cagr=fc,benchmark_cagr=bc,tracking_difference_cagr=fc-bc,tracking_error_annual=te,information_ratio=12*st.mean(act)/te if te>1e-12 else None,average_market_premium=st.mean(premium) if premium else None,market_price_observations=len(premium),scope='User-supplied levels; URL and numerical checks do not authenticate source content; use matched dates and adjusted growth NAV; no investment recommendation')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('csv_path',type=Path);p.add_argument('--output',type=Path,default=Path(__file__).resolve().parent/'output'/'optional_fund_nav_metrics.json');a=p.parse_args();result=analyse(a.csv_path);a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps(result,indent=2))
