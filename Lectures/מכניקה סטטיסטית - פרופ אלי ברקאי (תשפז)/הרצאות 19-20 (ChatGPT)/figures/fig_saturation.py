from pathlib import Path
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, save_vector, NAVY, BURGUNDY, OCHRE, SLATE
from scipy.special import zeta
from scipy.integrate import quad
import numpy as np
setup_hebrew_mpl()
c=zeta(1.5)
def density(lam):
    if lam==1: return c
    return 4/np.sqrt(np.pi)*quad(lambda x:x*x*lam*np.exp(-x*x)/(1-lam*np.exp(-x*x)),0,10,epsabs=1e-11)[0]
z=1-np.linspace(1,0,601)**2
d=np.array([density(t) for t in z])
assert (np.diff(d)>0).all()
fig,(left,right)=plt.subplots(1,2,figsize=(6.1,2.45))
fig.subplots_adjust(wspace=.37)
for ax in (left,right):
    ax.spines[['top','right']].set_visible(False)
    ax.grid(axis='y',alpha=.14)
left.plot(z,d,color=NAVY,lw=2.2)
y=density(.8)
left.plot([0,.8,.8],[y,y,0],ls='--',color=OCHRE,lw=1.25)
left.scatter([.8,1],[y,c],color=[OCHRE,NAVY],s=20,zorder=4)
left.axhline(3.25,color=BURGUNDY,lw=1.35)
left.text(.5,3.38,heb('אין חיתוך'),ha='center',color=BURGUNDY)
left.set(xlim=(0,1.035),ylim=(0,3.85),xlabel=r'$\lambda$',xticks=[0,.4,.8,1],yticks=[0,y,c],yticklabels=['0','1.259','2.612'])
left.set_title(heb(r'אכלוס המצבים המעוררים  $\mathrm{Li}_{3/2}(\lambda)$'),fontsize=10.5)
right.axvspan(c,4,color=OCHRE,alpha=.12)
right.plot(d,z,lw=2.2,color=NAVY)
right.plot([c,4],[1,1],lw=2.3,color=BURGUNDY)
right.plot([c,c],[0,1],ls='--',color=SLATE,lw=1)
right.scatter([y,c],[.8,1],color=[OCHRE,NAVY],s=20,zorder=4)
right.text(3.28,.45,heb('עיבוי'),ha='center',color=BURGUNDY)
right.set(xlim=(0,4),ylim=(0,1.12),xticks=[0,1,c,4],xticklabels=['0','1','2.612','4'],yticks=[0,.4,.8,1],xlabel=r'$\eta=\rho\Lambda_T^3$')
right.set_title(heb(r'הפוגסיות  $\lambda$'),fontsize=10.5)
fig.align_xlabels()
save_vector(fig,Path(__file__).resolve().with_suffix('.pdf'))
