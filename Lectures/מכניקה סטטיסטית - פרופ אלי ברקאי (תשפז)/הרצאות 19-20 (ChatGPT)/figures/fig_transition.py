from pathlib import Path
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, save_vector, NAVY, BURGUNDY, OCHRE, SLATE
import numpy as np
from scipy.special import zeta
from scipy.integrate import quad
setup_hebrew_mpl()
c=zeta(1.5)
u=np.linspace(0,1.3,501)**2
def reduced_T(w):
    if w==0: return 1.
    d=4/np.sqrt(np.pi)*quad(lambda y:y*y/np.expm1(y*y+w),0,12,epsabs=1e-11)[0]
    return (c/d)**(2/3)
temp=np.array([reduced_T(w) for w in u])
fig,(a,b)=plt.subplots(1,2,figsize=(6.05,2.2))
fig.subplots_adjust(wspace=.4)
for ax in (a,b):
    ax.spines[['top','right']].set_visible(False)
    ax.axvspan(0,1,color=NAVY,alpha=.065)
    ax.axvline(1,lw=1,ls='--',color=SLATE)
    ax.set(xlim=(0,1.8),xticks=[0,.5,1,1.5],xlabel=r'$T/T_c$')
t=np.linspace(0,1.8,541)
a.plot(t,np.maximum(1-t**1.5,0),lw=2.35,color=NAVY)
a.set(ylim=(-.065,1.05),yticks=[0,.5,1],ylabel=r'$N_0/N$')
a.scatter([.5],[1-.5**1.5],color=OCHRE,s=23,zorder=3)
a.text(.46,.22,heb('עיבוי'),color=NAVY,ha='center')
b.plot([0,1],[0,0],color=BURGUNDY,lw=2.35)
b.plot(temp,-temp*u,lw=2.35,color=BURGUNDY)
b.set(ylim=(-1.25,.08),yticks=[-1,-.5,0],ylabel=r'$\mu/(k_BT_c)$')
b.text(.47,-.32,r'$\lambda=1$',ha='center',color=BURGUNDY)
fig.align_xlabels()
save_vector(fig,Path(__file__).resolve().with_suffix('.pdf'))
