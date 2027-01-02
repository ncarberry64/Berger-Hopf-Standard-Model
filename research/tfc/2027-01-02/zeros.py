"""Find scalar matches after the profile scan. Differentiate without holding a force fixed."""
from packets import *
from scipy.optimize import brentq

def tangents(x,args,y,is_e):
    # Only on an initially pure electric or magnetic slice. Time coordinate t.
    a=wave(x,*args,local=True)
    J=a['J'];H=a['H'];b=a['beta'];db=a['betap'];v=x[10:20]
    Ein=a['e'];Ep=a['ep'];rad=a['er'];ang=a['ev']
    erp=a['lg']*rad+a['G']*a['px']*a['pxx']
    evp=Ep-erp
    nu=J@y[10:13]
    # Time derivatives of the three energies and the shift source P=pi p'.
    if is_e:
        de=(nu-a['ke']@v+2*db-b*a['la'])*Ein+b*Ep
        de_r=de_a=np.zeros_like(de)
        dP=Ep+a['la']*Ein
    else:
        de=np.zeros_like(Ein)
        de_r=(nu+a['kr']@v+2*db-b*a['lg'])*rad+b*erp
        de_a=(nu+a['kv']@v-b*a['lv'])*ang+b*evp
        dP=erp-evp+a['lg']*rad+a['lv']*ang
    return (Ein,0.*rad,0.*ang,de,de_r,de_a,dP) if is_e else (0.*Ein,rad,ang,de,de_r,de_a,dP)
def weak(x,args,dt,raw):
    a=wave(x,*args,local=True)
    e0,er,ev,t0,tr,tv,tp=raw
    ee=e0+dt*t0;er=er+dt*tr;ev=ev+dt*tv;P=dt*tp
    e=ee+er+ev;T=ee+er-ev
    J=a['J'];H=a['H'];wt=a['wt'];b=a['beta'];db=a['betap']
    r=a['la']*ee+a['lg']*er+a['lv']*ev
    # Field part of dH_m/dt at fixed q,m with all gauge spatial derivatives
    # integrated onto the multiplier tests. No end term for compact support.
    j0=(wt*(db*T-b*r))@J-(wt*(b*e+a['alpha']*a['G']*P))@a['Jp']
    j1=(wt*(r+db*P))@H-(wt*(T+b*P))@a['Hp']
    dq=a['ke']*ee[:,None]-a['kr']*er[:,None]-a['kv']*ev[:,None]
    return dict(U=dict(load=wt@dq,lv=(J.T*wt)@dq,gauge=np.r_[j0,j1]),
           lapse=(wt*e)@J,ll=(J.T*(wt*e))@J)
def jerk_check(x,arr,args,pkt,label):
    y=instant(x,arr,[pkt],[label],True)
    raw=tangents(x,args,y,label=='E')
    N=trace(x)[2]
    def f(dt):
        xt=x+dt*np.r_[x[10:20],y]
        packet=weak(xt,args,dt,raw)
        return instant(xt,arr,[packet],['U'])['aw']
    check=weak(x,args,0.,raw)
    assert max(abs(instant(x,arr,[check],['U'],True)-y))<1.e-7
    def jrk(h):return (8*(f(h)-f(-h))-(f(2*h)-f(-2*h)))/(12*h*N)
    return np.array([jrk(h) for h in [8e-6,4e-6,2e-6]])
def main():
    rows=[]
    for n in (48,64,80):
        arr=basis(n)
        for case,raw in start.items():
            base=prepare(raw,0.,arr)
            def test(at,finish=False):
                args=(at*np.pi/4,.042*np.pi/4,n,.01)
                packet=wave(base,*args)
                x,err=corrected(base,arr,[packet])
                a,b=[instant(x,arr,[packet],[label]) for label in ['E','M']]
                if not finish:return a['aw']-b['aw']
                jr=jerk_check(x,arr,args,packet,'E')-jerk_check(x,arr,args,packet,'M')
                return dict(n=n,case=case,position=at,constraint=err,
                       **{k:a[k]-b[k] for k in ['aw','ad','att1','att2','att3','A_em','B_em']},
                       j8=jr[0],j4=jr[1],j2=jr[2],spread=np.ptp(jr))
            for interval in [(.1,.3),(.8,.9)]:
                at=brentq(test,*interval,xtol=2.e-10)
                row=test(at,True);rows.append(row)
                assert abs(row['aw'])<1e-8
                if n==64:print(case,*(f'{v:.10g}' for v in list(row.values())[2:]))
    write('zeros',rows)
if __name__=='__main__':main()
