from pathlib import Path
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, save_vector, NAVY, BURGUNDY, OCHRE, SLATE
import numpy as np
setup_hebrew_mpl()
fig,axes=plt.subplots(1,2,figsize=(6.25,2.53),layout='constrained',sharey=True)
x=np.linspace(-2.3,2.3,500)
for ax,h,title in zip(axes,[1.34,.68],[heb(r'שדה חזק $H>H_{c2}$'),heb(r'שדה חלש יותר $H<H_{c2}$')]):
    ax.plot(x,h*h*x*x,color=NAVY,lw=2)
    ax.axhline(1,color=BURGUNDY,ls='--')
    ax.text(1.93,1.08,r'$\mu$',color=BURGUNDY,ha='center')
    q=1/np.sqrt(h)
    ax.plot([-q,q],[h,h],color=OCHRE,lw=2.8)
    ax.text(0,h+.08 if h>1 else h-.25,r'$E_0$',color=OCHRE,ha='center')
    ax.set(xlim=(-2.3,2.3),ylim=(0,2.02),xticks=[-2,0,2],xlabel=r'$x/\xi$')
    ax.set_title(title)
    ax.spines[['top','right']].set_visible(False)
    assert np.isclose(h**2*q**2,h)
axes[0].set_ylabel(heb(r'אנרגיה ביחידות $\mu$'))
fig.align_xlabels()
save_vector(fig, Path(__file__).resolve().with_suffix(".pdf"))
