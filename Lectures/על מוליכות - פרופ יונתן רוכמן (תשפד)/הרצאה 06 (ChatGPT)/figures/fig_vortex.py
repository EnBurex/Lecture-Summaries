from pathlib import Path
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, save_vector, NAVY, BURGUNDY, OCHRE, SLATE
from scipy.special import k0,k1
from scipy.integrate import quad
import numpy as np
setup_hebrew_mpl()
fig,axes=plt.subplots(1,2,figsize=(6.25,2.65),layout='constrained')
s=np.geomspace(.02,6,600)
ax=axes[0]
ax.plot(s,k0(s),lw=2.3,color=NAVY,label=r'$K_0(s)$')
u=s[s<.75]
ax.plot(u,np.log(2/u)-np.euler_gamma,lw=1.6,ls='--',color=BURGUNDY,label=r'$\ln(2/s)-\gamma$')
ax.set_xscale('log')
ax.set_xticks([.02,.1,1,5],['0.02','0.1','1','5'])
ax.set_title(heb('השדה מחוץ לליבה'))
ax.set(xlabel=r'$s=r/\lambda$',ylabel=r'$2\pi\lambda^2 B/\Phi_0$',xlim=(.02,6),ylim=(0,4.25))
ax.legend(frameon=False,loc='upper right',fontsize=10)
ax=axes[1]
ax.plot(s,1-s*k1(s),color=NAVY,lw=2.2)
ax.plot(s,s*k1(s),'--',color=BURGUNDY,lw=2)
ax.set_title(heb('שתי התרומות לפלוקסואיד'))
ax.text(3.55,.79,r'$\Phi(r)/\Phi_0$',va='top',color=NAVY)
ax.text(2.3,.32,r'$sK_1(s)$',color=BURGUNDY)
ax.set(xlabel=r'$s=r/\lambda$',xlim=(0,5),ylim=(0,1.05),yticks=[0,.5,1])
for ax in axes:
    ax.spines[['top','right']].set_visible(False)
    ax.grid(alpha=.15,color=SLATE)
for r in [.1,1,2,5,40]:
    assert np.isclose(quad(lambda x:x*k0(x),0,r)[0],1-r*k1(r),atol=1e-10)
fig.align_xlabels()
save_vector(fig, Path(__file__).resolve().with_suffix(".pdf"))
