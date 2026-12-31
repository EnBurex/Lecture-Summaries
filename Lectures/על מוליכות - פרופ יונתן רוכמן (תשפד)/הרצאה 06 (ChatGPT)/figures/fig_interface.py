from pathlib import Path
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, save_vector, NAVY, BURGUNDY, OCHRE, SLATE
import numpy as np
from scipy.integrate import solve_bvp, simpson

def wall(k):
    # Match the two half-lines at f(0)=1/2 to remove the translation zero mode.
    size = 16 * max(1, 1/k)
    t = np.linspace(0, size, 600)
    def guess(x):
        f = .5*(1+np.tanh(k*x/1.6))
        s = 1/np.sqrt(k)
        z = (x+0.55/k)/s
        return np.array([f,2*k*f*(1-f)/1.6,-s*np.logaddexp(0,-z),1/(1+np.exp(z))])
    def rhs(y):
        f,d,a,b = y
        return np.array([d,k*k*((a*a/2-1)*f+f**3),b,a*f*f])
    def match(u,v):
        return [v[0],v[3]-1,v[4]-1,v[6],u[0]-.5,u[4]-.5,u[2]-u[6],u[3]-u[7]]
    initial=np.vstack((guess(-t),guess(t)))
    target=k
    for k in np.geomspace(1/np.sqrt(2),target,10):
        sol = solve_bvp(lambda x,y: np.vstack((-rhs(y[:4]),rhs(y[4:]))),
                    match,t,initial,tol=2e-7,max_nodes=30000)
        assert sol.success, (k,sol.message)
        initial=sol.sol(t)
    x = np.linspace(-size,size,16001)
    p = sol.sol(abs(x))
    f,d,a,b = np.where(x<0,p[:4],p[4:])
    invariant = 2*(d/k)**2+(2-a*a)*f*f-f**4+b*b
    assert np.max(abs(invariant-1)) < 2e-6
    energy = simpson(4*(d/k)**2+2*b*(b-1),x=x)
    alt = simpson((1-b)**2-f**4,x=x)
    assert abs(energy-alt)<1e-5
    print(k,energy,alt)
    return x, f, b, energy, 4*(d/k)**2 + 2*b*(b-1)

if __name__ == "__main__":
    setup_hebrew_mpl()
    fig,axes=plt.subplots(1,3,figsize=(6.35,2.22),sharey=True,layout='constrained')
    for ax,k,kname,sign in zip(axes,[.2,1/np.sqrt(2),4],['0.2',r'1/\sqrt{2}','4'],['>','=','<']):
        x,f,b,E,_=wall(k)
        assert {'>': E>0,'=': abs(E)<1e-6,'<': E<0}[sign]
        ax.plot(x,f,color=NAVY,lw=2)
        ax.plot(x,b,'--',color=BURGUNDY,lw=1.9)
        ax.set(xlim=(-9,9),ylim=(-.04,1.05),xticks=[-8,0,8],yticks=[0,.5,1],xlabel=r'$x/\lambda$')
        ax.set_title(r'$\kappa='+kname+r',\quad\sigma'+sign+'0$',fontsize=11)
        ax.grid(alpha=.14,color=SLATE)
        ax.spines[['right','top']].set_visible(False)
        ax.text(.05,.72,r'$b$',transform=ax.transAxes,color=BURGUNDY,fontsize=12)
        ax.text(.88,.72,r'$f$',transform=ax.transAxes,color=NAVY,fontsize=12)
    axes[0].set_ylabel(heb('שדה ומשרעת מנורמלים'))
    fig.align_xlabels()
    save_vector(fig, Path(__file__).resolve().with_suffix(".pdf"))
