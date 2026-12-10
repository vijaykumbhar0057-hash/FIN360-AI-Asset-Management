"""FIN360 Module 3 research engine, stages 4–12. Python 3.10+, standard library only."""
from pathlib import Path
from contextlib import closing
import csv, json, math, statistics as st, itertools, sqlite3, hashlib, random, html, argparse, calendar
ROOT=Path(__file__).resolve().parent
A=('N50','NN50','NM150','NS250'); N=4; EQ=[.25]*4

def read(p):
    with Path(p).open(newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def dot(a,b):return math.fsum(x*y for x,y in zip(a,b))
def mv(s,w):return [dot(row,w) for row in s]
def variance(s,w):return dot(w,mv(s,w))
def vol(s,w):return math.sqrt(max(0,variance(s,w)))
def cov(x):return [[st.covariance(i,j)*12 for j in zip(*x)] for i in zip(*x)]
def shrink(s,l):return [[v if i==j else v*(1-l) for j,v in enumerate(row)] for i,row in enumerate(s)]
def mean_returns(x):return [12*st.mean(c) for c in zip(*x)]
def solve(a,b):
    """Small dense linear system with partial pivoting."""
    m=[list(r)+[v] for r,v in zip(a,b)];n=len(b)
    for i in range(n):
        k=max(range(i,n),key=lambda j:abs(m[j][i]));m[i],m[k]=m[k],m[i]
        p=m[i][i]
        if abs(p)<1e-12:raise ValueError('Singular system')
        m[i]=[v/p for v in m[i]]
        for j in range(n):
            if j!=i:
                f=m[j][i];m[j]=[u-f*v for u,v in zip(m[j],m[i])]
    return [r[-1] for r in m]
def feasible(w,cap):return abs(sum(w)-1)<1e-7 and min(w)>=-1e-8 and max(w)<=cap+1e-8

def minvar(s,cap=1,mu=None,target=None):
    """Enumerate all active box faces; solve equality constrained quadratic on each.
    Global solution for positive definite covariance, four assets. No shorting."""
    best=None
    for state in itertools.product((0,1,2),repeat=N): # zero, free, cap
        f=[i for i in range(N) if state[i]==1]; w=[cap if v==2 else 0. for v in state]
        rem=1-sum(w)
        if rem < -1e-8 or rem>len(f)*cap+1e-8:continue
        if f:
            rows=[[1.]*len(f)];rhs=[rem]
            if target is not None:
                rows.append([mu[i] for i in f]);rhs.append(target-dot(mu,w))
            # vertex or equal expected return constraint can be redundant
            if len(f)==1:
                w[f[0]]=rem
            else:
                if len(rows)==2 and max(rows[1])-min(rows[1])<1e-12:
                    if abs(rhs[1]-rows[1][0]*rem)>1e-8:continue
                    rows=rows[:1];rhs=rhs[:1]
                h=len(rows);mat=[[s[i][j] for j in f]+[rows[k][q] for k in range(h)] for q,i in enumerate(f)]
                mat += [r+[0.]*h for r in rows]
                vec=[-dot(s[i],w) for i in f]+rhs
                try:z=solve(mat,vec)
                except ValueError:continue
                for i,v in zip(f,z):w[i]=v
        if not feasible(w,cap) or (target is not None and abs(dot(mu,w)-target)>1e-7):continue
        v=variance(s,w)
        if best is None or v<best[0]:best=(v,[max(0.,min(cap,q)) for q in w])
    if best is None:raise ValueError('Infeasible optimisation')
    return best[1]
def maxret(mu,cap):
    w=[0.]*N;left=1.
    for i in sorted(range(N),key=lambda i:mu[i],reverse=True):
        w[i]=min(cap,left);left-=w[i]
    return w

def tangent(s,mu,rf,cap):
    if max(mu)<=rf:raise ValueError('Positive excess expected return required for this tangency routine')
    lo=dot(mu,minvar(s,cap));hi=dot(mu,maxret(mu,cap))
    if hi<=rf:raise ValueError('No feasible positive expected excess return')
    def at(t):
        w=minvar(s,cap,mu,t);return (dot(mu,w)-rf)/vol(s,w),w
    if hi-lo<1e-10:return minvar(s,cap)
    for _ in range(36):
        x=lo+(hi-lo)/3;y=hi-(hi-lo)/3
        if at(x)[0]<at(y)[0]:lo=x
        else:hi=y
    return max([at(lo),at(hi),at((lo+hi)/2)],key=lambda a:a[0])[1]
def riskparity(s):
    """Positive coordinate descent on 0.5*x'Sx - sum(b*log x). Normalize afterwards."""
    x=[1.]*N;b=1/N
    for _ in range(10000):
        old=x[:]
        for i in range(N):
            c=sum(s[i][j]*x[j] for j in range(N) if j!=i)
            x[i]=2*b/(math.sqrt(c*c+4*s[i][i]*b)+c)
        if max(abs(u-v) for u,v in zip(old,x))<1e-11:break
    else:raise ValueError('Risk parity failed to converge')
    return [v/sum(x) for v in x]
def riskshares(s,w):
    v=variance(s,w);return [u*z/v for u,z in zip(w,mv(s,w))]
def quantile(x,p):
    z=sorted(x);h=(len(z)-1)*p;i=math.floor(h);return z[i]+(h-i)*(z[min(i+1,len(z)-1)]-z[i])
def tailmean(loss,p):
    z=sorted(loss,reverse=True);mass=len(z)*(1-p);k=int(mass);return (sum(z[:k])+(mass-k)*z[min(k,len(z)-1)])/mass

def wealth(r):return math.prod(1+x for x in r)
def mdd(r):
    v=peak=1.;d=0.
    for x in r:v*=1+x;peak=max(peak,v);d=min(d,v/peak-1)
    return d

def metrics(r,b,rf):
    excess=[x-rf for x in r];active=[x-y for x,y in zip(r,b)];s=st.stdev(r)*math.sqrt(12);beta=st.covariance(r,b)/st.variance(b)
    alpha=12*(st.mean(excess)-beta*(st.mean(b)-rf));dd=math.sqrt(st.mean(min(0,x)**2 for x in excess))*math.sqrt(12);te=st.stdev(active)*math.sqrt(12)
    return dict(months=len(r),cumulative=wealth(r)-1,cagr=wealth(r)**(12/len(r))-1,annual_arithmetic=12*st.mean(r),annual_vol=s,benchmark_cagr=wealth(b)**(12/len(b))-1,beta=beta,jensen_alpha_annual=alpha,capm_fitted_return_annual=12*(rf+beta*(st.mean(b)-rf)),sharpe=12*st.mean(excess)/s if s>0 else None,sortino=12*st.mean(excess)/dd if dd>0 else None,treynor=12*st.mean(excess)/beta if abs(beta)>1e-12 else None,tracking_error=te,information_ratio=12*st.mean(active)/te if te>1e-12 else None,max_drawdown=mdd(r),downside_dev=dd)
def regression(x,y,ridge=0):
    # intercept unpenalized; standardize predictors outside when needed
    z=[[1.]+list(r) for r in x];p=len(z[0]);xt=list(zip(*z));h=[[dot(a,b)+(ridge if i==j and i>0 else 0) for j,b in enumerate(xt)] for i,a in enumerate(xt)];return solve(h,[dot(a,y) for a in xt])
def ridge_prediction(x,t,penalty):
    # features at t use only t-1; target last observed for training is t-1
    # pooled across four sleeves; standardization computed solely on training observations
    def feat(k,i):return [x[k-1][i],wealth([r[i] for r in x[k-3:k]])-1,st.stdev(r[i] for r in x[k-3:k])]
    train=[(feat(k,i),x[k][i]) for k in range(3,t) for i in range(N)];xx=[a for a,b in train];yy=[b for a,b in train];means=[st.mean(c) for c in zip(*xx)];std=[max(st.stdev(c),1e-8) for c in zip(*xx)]
    def scale(a):return [(v-m)/s for v,m,s in zip(a,means,std)]
    coef=regression([scale(a) for a in xx],yy,penalty)
    return [dot(coef,[1.]+scale(feat(t,i))) for i in range(N)]
def top2(scores):
    sel=sorted(range(N),key=lambda i:(-scores[i],i))[:2];return [.5 if i in sel else 0. for i in range(N)]

def simulate(x,b,dates,cfg):
    train=cfg['training_months'];cost=cfg['transaction_cost_bps']/10000;rf=(1+cfg['annual_effective_risk_free'])**(1/12)-1
    strategies=('equal_weight','buy_hold','rolling_gmv','rolling_risk_parity','momentum_3m','low_vol_6m','ridge_experiment');paths=[];scores=[];summary=[]
    for name in strategies:
        drift=EQ[:];v=cfg['initial_wealth'];rets=[]
        for t in range(train,len(x)):
            past=x[t-train:t];s=shrink(cov(past),cfg['covariance_shrinkage'])
            if name=='buy_hold':w=drift[:]
            elif name=='equal_weight':w=EQ[:]
            elif name=='rolling_gmv':w=minvar(s,cfg['max_asset_weight'])
            elif name=='rolling_risk_parity':w=riskparity(s)
            elif name=='momentum_3m':w=top2([wealth([r[i] for r in past[-3:]]) for i in range(N)])
            elif name=='low_vol_6m':w=top2([-st.stdev(r[i] for r in past[-6:]) for i in range(N)])
            else:
                pred=ridge_prediction(x,t,cfg['ridge_penalty']);w=top2(pred)
                scores.extend(dict(month_end=dates[t],asset_id=a,predicted=pred[i],actual=x[t][i],training_through=dates[t-1]) for i,a in enumerate(A))
            turnover=sum(abs(a-z) for a,z in zip(w,drift))*.5 # one-way turnover convention
            gross=dot(w,x[t]);net=(1-cost*turnover)*(1+gross)-1;v*=1+net;rets.append(net)
            drift=[w[i]*(1+x[t][i])/(1+gross) for i in range(N)]
            paths.append(dict(strategy=name,month_end=dates[t],training_through=dates[t-1],**{a:w[i] for i,a in enumerate(A)},turnover=turnover,gross_return=gross,net_return=net,wealth_inr=v,benchmark_return=b[t]))
        summary.append(dict(strategy=name,**metrics(rets,b[train:],rf),ending_wealth=v,total_turnover=sum(p['turnover'] for p in paths if p['strategy']==name)))
    br=b[train:];summary.append(dict(strategy='N500_benchmark',**metrics(br,br,rf),ending_wealth=cfg['initial_wealth']*wealth(br),total_turnover=0.))
    return paths,summary,scores

def run(out=ROOT/'output',data=ROOT/'data'):
    cfg=json.loads((data/'config.json').read_text());rows=read(data/'monthly_returns.csv');checks=[]
    def check(n,ok,detail=''):
        if not ok:raise ValueError(f'{n}: {detail}')
        checks.append(dict(check=n,status='PASS',detail=str(detail)))
    def near(a,b,tol=1e-9):return abs(a-b)<=tol
    dates=[r['month_end'] for r in rows];old=read(ROOT/'legacy/stage3/data/monthly_returns.csv');check('baseline_rows_identical',rows==old,'Inherited historical data, not fresh download');check('month_count',len(rows)==28);check('config',0<=cfg['covariance_shrinkage']<=1 and .25<=cfg['max_asset_weight']<=1 and 6<=cfg['training_months']<=len(rows)-2 and cfg['initial_wealth']>0 and 0<=cfg['transaction_cost_bps']<1000 and .5<cfg['confidence']<1 and cfg['ridge_penalty']>0 and cfg['annual_effective_risk_free']>-1 and len(cfg['expected_annual_returns'])==N and all(math.isfinite(z) for z in cfg['expected_annual_returns']))
    x=[[float(r[a])/100 for a in A] for r in rows];b=[float(r['N500'])/100 for r in rows];check('finite_returns',all(math.isfinite(v) and v>-1 for row in x for v in row) and all(math.isfinite(v) and v>-1 for v in b));s=cov(x);cs=shrink(s,cfg['covariance_shrinkage']);mu=cfg['expected_annual_returns'];rf=(1+cfg['annual_effective_risk_free'])**(1/12)-1;rfann=12*rf;cap=cfg['max_asset_weight'];p=[dot(EQ,z) for z in x]
    check('stage3_vol',near(vol(s,EQ),st.stdev(p)*math.sqrt(12)));check('source_symmetry',all(near(s[i][j],s[j][i]) for i in range(N) for j in range(N)));check('shrink_diag',all(near(s[i][i],cs[i][i]) for i in range(N)))
    # check positive definiteness via Cholesky, and condition proxy via infinity norm
    def condition(mat):
        inv=list(zip(*[solve(mat,[float(i==j) for i in range(N)]) for j in range(N)]));return max(sum(abs(v) for v in r) for r in mat)*max(sum(abs(v) for v in r) for r in inv)
    def pd(mat):
        l=[[0.]*N for _ in range(N)]
        for i in range(N):
            for j in range(i+1):
                d=mat[i][j]-dot(l[i][:j],l[j][:j]);l[i][j]=math.sqrt(d) if i==j else d/l[j][j]
        return all(l[i][i]>0 for i in range(N))
    check('positive_definite_sample',pd(s));check('positive_definite_shrunk',pd(cs))
    def allocation(name,w,mat,expected=mu):return dict(strategy=name,**{a:w[i] for i,a in enumerate(A)},expected_annual=dot(expected,w),annual_vol=vol(mat,w),expected_sharpe=(dot(expected,w)-rfann)/vol(mat,w),sample_vol=vol(s,w),**{a+'_risk_share':riskshares(mat,w)[i] for i,a in enumerate(A)})
    g=minvar(cs);gc=minvar(cs,cap);tw=tangent(cs,mu,rfann,cap);rp=riskparity(cs)
    portfolios=[allocation('equal_weight',EQ,cs),allocation('GMV_long_only',g,cs),allocation('GMV_capped',gc,cs),allocation('tangency_capped',tw,cs),allocation('risk_parity_uncapped',rp,cs)]
    for q in portfolios:
        w=[q[a] for a in A];check('weight_'+q['strategy'],feasible(w,cap if q['strategy'].endswith('capped') and 'uncapped' not in q['strategy'] else 1));check('risk_sum_'+q['strategy'],near(sum(q[a+'_risk_share'] for a in A),1))
    check('GMV_order',vol(cs,g)<=vol(cs,gc)+1e-10<=vol(cs,EQ)+1e-9);check('risk_parity',max(abs(q-.25) for q in riskshares(cs,rp))<1e-8)
    frontier=[];lo=dot(mu,gc);hi=dot(mu,maxret(mu,cap))
    for i in range(41):
        target=lo+(hi-lo)*i/40;w=minvar(cs,cap,mu,target);q=allocation(f'frontier_{i:02d}',w,cs);q['target']=target;frontier.append(q);check('frontier_'+str(i),feasible(w,cap) and near(q['expected_annual'],target,1e-7))
    check('frontier_vol_monotonic',all(a['annual_vol']<=z['annual_vol']+1e-8 for a,z in zip(frontier,frontier[1:])));check('tangency_grid',portfolios[3]['expected_sharpe']>=max(q['expected_sharpe'] for q in frontier)-1e-6)
    sensitivity=[]
    for lam in (0,.2,.5,1):
        mat=shrink(s,lam);sensitivity.append(dict(shrinkage=lam,condition_inf=condition(mat),**allocation('GMV_capped',minvar(mat,cap),mat)))
    cal=[dict(risky_weight=k/10,cash_weight=1-k/10,expected_annual=rfann+k/10*(dot(mu,tw)-rfann),annual_vol=k/10*vol(cs,tw)) for k in range(11)]
    m=[dict(asset_id=a,**metrics(r,b,rf)) for a,r in zip((*A,'N500','MODEL_PORTFOLIO'),(*zip(*x),b,p))]
    check('benchmark_beta',near(m[4]['beta'],1));check('benchmark_alpha',near(m[4]['jensen_alpha_annual'],0));check('benchmark_IR_undefined',m[4]['information_ratio'] is None)
    # two factor descriptive OLS; factors are not published Fama-French series
    size=[r[3]-r[0] for r in x];factors=[[r-rf,z] for r,z in zip(b,size)];factor_rows=[]
    for a,r in zip((*A,'MODEL_PORTFOLIO'),(*zip(*x),p)):
        y=[z-rf for z in r];coef=regression(factors,y);fit=[dot(coef,[1]+z) for z in factors];res=[u-v for u,v in zip(y,fit)];r2=1-sum(v*v for v in res)/sum((v-st.mean(y))**2 for v in y);factor_rows.append(dict(asset_id=a,intercept_annual=coef[0]*12,market_loading=coef[1],size_spread_loading=coef[2],r_squared=r2,observations=len(y)));check('OLS_'+a,abs(sum(res))<1e-8 and -1e-8<=r2<=1+1e-8)
    confidence=cfg['confidence'];loss=[-v for v in p];n=st.NormalDist();z=n.inv_cdf(confidence);normal_var=st.mean(loss)+st.stdev(loss)*z;normal_es=st.mean(loss)+st.stdev(loss)*n.pdf(z)/(1-confidence)
    rng=random.Random(360);boot=[rng.choice(loss) for _ in range(10000)]
    tail=[dict(method='historical_linear_quantile_fractional_tail',var=quantile(loss,confidence),expected_shortfall=tailmean(loss,confidence)),dict(method='normal_parametric',var=normal_var,expected_shortfall=normal_es),dict(method='iid_empirical_bootstrap_10000',var=quantile(boot,confidence),expected_shortfall=tailmean(boot,confidence))]
    for q in tail:q.update(confidence=confidence,horizon='one_month',var_inr=q['var']*cfg['initial_wealth'],es_inr=q['expected_shortfall']*cfg['initial_wealth']);check('tail_'+q['method'],q['expected_shortfall']+1e-12>=q['var'])
    stress=[]
    for name,shock in [('broad_equity_shock',[-.10]*4),('smallcap_shock',[-.05,-.10,-.15,-.25]),('recovery', [.05,.08,.10,.12]),('worst_observed_portfolio_month',x[p.index(min(p))])]:
        ret=dot(EQ,shock);stress.append(dict(scenario=name,**{a:shock[i] for i,a in enumerate(A)},portfolio_return=ret,pnl_inr=ret*cfg['initial_wealth']))
    funds=[]
    for r in read(data/'fund_factsheets.csv'):
        q={**r,**{k:float(r[k]) for k in ('nav_inr','ter_pct','aum_cr','fund_annual_pct','benchmark_annual_pct')},'period_years':int(r['period_years'])};q['tracking_difference_pp']=q['fund_annual_pct']-q['benchmark_annual_pct'];q['fund_growth_10000']=10000*(1+q['fund_annual_pct']/100)**q['period_years'];q['benchmark_growth_10000']=10000*(1+q['benchmark_annual_pct']/100)**q['period_years'];funds.append(q)
    check('fund_snapshot_not_in_training',all(r['as_of']>dates[-1] for r in funds));check('fund_rows',len(funds)==9)
    paths,backtests,scores=simulate(x,b,dates,cfg);check('path_count',len(paths)==7*(len(x)-cfg['training_months']));check('forecast_count',len(scores)==4*(len(x)-cfg['training_months']));check('no_lookahead',all(q['training_through']<q['month_end'] for q in paths+scores));check('backtest_weights',all(feasible([r[a] for a in A],1) for r in paths));check('cost_deduction',all(r['net_return']<=r['gross_return']+1e-12 for r in paths));check('turnover_range',all(0<=r['turnover']<=1+1e-9 for r in paths));check('buy_hold_turnover',all(abs(r['turnover'])<1e-10 for r in paths if r['strategy']=='buy_hold'))
    for q in backtests[:-1]:check('wealth_'+q['strategy'],near(q['ending_wealth'],cfg['initial_wealth']*wealth([r['net_return'] for r in paths if r['strategy']==q['strategy']]),1e-6))
    ml=[dict(model='pooled_ridge_lagged_features',predictions=len(scores),rmse=math.sqrt(st.mean((q['predicted']-q['actual'])**2 for q in scores)),zero_baseline_rmse=math.sqrt(st.mean(q['actual']**2 for q in scores)),direction_accuracy=st.mean((q['predicted']>0)==(q['actual']>0) for q in scores),scope='Exploratory walk-forward, dependent sleeve observations, not validated alpha')]
    matrix=[dict(asset_i=a,asset_j=z,sample_annual=s[i][j],shrunk_annual=cs[i][j],correlation=s[i][j]/math.sqrt(s[i][i]*s[j][j])) for i,a in enumerate(A) for j,z in enumerate(A)]
    # source register, separate assumption register
    inputs=[dict(parameter=k,value=json.dumps(v),classification='ILLUSTRATIVE_ASSUMPTION',source='data/config.json') for k,v in cfg.items()];market=[dict(month_end=d,**{a:x[i][j] for j,a in enumerate(A)},N500=b[i],MODEL_PORTFOLIO=p[i],source_url=rows[i]['source_url']) for i,d in enumerate(dates)]
    tables=dict(market=market,assumptions=inputs,covariance=matrix,allocations=portfolios,efficient_frontier=frontier,allocation_sensitivity=sensitivity,capital_allocation_line=cal,performance=m,factor_exposures=factor_rows,tail_risk=tail,stress_tests=stress,fund_comparison=funds,backtest_path=paths,backtest_summary=backtests,ml_predictions=scores,ml_summary=ml,validation=checks)
    out.mkdir(parents=True,exist_ok=True)
    for name,rs in tables.items():
        with (out/(name+'.csv')).open('w',newline='',encoding='utf8') as f:w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
    with closing(sqlite3.connect(out/'fin360_m3_final.sqlite')) as db,db:
        for name,rs in tables.items():
            cols=list(rs[0]);types=['REAL' if any(isinstance(r[c],(int,float)) for r in rs) else 'TEXT' for c in cols];db.execute(f'DROP TABLE IF EXISTS "{name}"');db.execute(f'CREATE TABLE "{name}" ('+', '.join(f'"{c}" {t}' for c,t in zip(cols,types))+')');db.executemany(f'INSERT INTO "{name}" VALUES ('+','.join('?' for c in cols)+')',[tuple(r[c] for c in cols) for r in rs])
    manifest=dict(module_id='FIN360_M3',stage_id='S12',analysis_start=dates[0],analysis_end=dates[-1],fund_snapshot='2026-07-31',checks=len(checks),tables={k:len(v) for k,v in tables.items()},input_sha256={q.name:hashlib.sha256(q.read_bytes()).hexdigest() for q in data.iterdir() if q.is_file()},limitations='28 rounded monthly TRI observations; research only; assumptions not forecasts; no native PBIX; fund snapshot is not a NAV series.')
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8');make_html(tables,out)
    return tables

def make_html(tables,out):
    payload=json.dumps(tables,allow_nan=False).replace('</','<\\/')
    template=(ROOT/'docs/dashboard_template.html').read_text(encoding='utf8');(out/'dashboard.html').write_text(template.replace('__DATA__',payload),encoding='utf8')
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--out',type=Path,default=ROOT/'output');args=parser.parse_args();t=run(args.out);print(f'PASS: {len(t["validation"])} checks | {len(t)} tables | dashboard.html');print('Research period: March 2024 - June 2026; fund snapshot July 2026 (separate).')
