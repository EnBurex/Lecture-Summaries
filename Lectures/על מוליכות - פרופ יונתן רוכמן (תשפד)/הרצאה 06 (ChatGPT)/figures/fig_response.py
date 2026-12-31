from pathlib import Path
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, save_vector, NAVY, BURGUNDY, OCHRE, SLATE
import numpy as np
setup_hebrew_mpl()
fig,axes=plt.subplots(1,2,figsize=(6.3,2.55),layout="constrained")
h=np.linspace(0,1.65,600)
ax=axes[0]
ax.plot(h,-h*h,color=BURGUNDY,lw=2)
ax.axhline(-1,color=NAVY,lw=2)
ax.plot([1,1],[-1,0],ls=':',color=SLATE)
ax.scatter([1],[-1],color=OCHRE,zorder=4)
ax.text(.18,-1.39,r'$g_{\rm S}$',color=NAVY,fontsize=12)
ax.text(.62,-.28,r'$g_{\rm N}$',color=BURGUNDY,fontsize=12)
ax.set(xlim=(0,1.65),ylim=(-2.8,.14),xticks=[0,1,1.5],yticks=[-2,-1,0],xlabel='$H/H_c$',ylabel=r'$g\,/\,(H_c^2/8\pi)$')
ax.set_title(heb("שתי הפאזות האחידות"))
ax=axes[1]
# Illustrative reversible crossover, not a microscopic prediction.
h1,h2=.54,2.6
# Enforce the condensation-energy sum rule on the schematic branch.
power=(1-h1*h1)/(2*h1*(h2-h1)-(1-h1*h1))
assert np.isclose(h1*h1/2 + h1*(h2-h1)*power/(1+power), .5)
x=np.linspace(h1,h2,501)
m=h1*(1-((x-h1)/(h2-h1))**power)
ax.plot([0,1],[0,1],color=NAVY,lw=2.5)
ax.plot([1,1],[1,0],color=NAVY,ls=':',lw=1.6)
ax.plot([1,2.85],[0,0],color=NAVY,lw=2.2)
ax.plot(np.r_[0,x,2.85],np.r_[0,m,0],color=BURGUNDY,lw=2,ls='--')
ax.axvspan(h1,h2,color=OCHRE,alpha=.10)
ax.text(.72,.89,'I',color=NAVY,fontsize=12)
ax.text(1.38,.34,'II',color=BURGUNDY,fontsize=12)
ax.text(1.74,.65,heb("מצב מעורב"),ha="center",color=OCHRE)
ax.set(xlim=(0,2.85),ylim=(-.055,1.08),yticks=[0,1],xlabel='$H$',ylabel=r'$-4\pi M/H_c$')
ax.set_xticks([0,h1,1,h2],['0','$H_{c1}$','$H_c$','$H_{c2}$'])
ax.set_title(heb("תגובת המגנטיזציה"))
for ax in axes:
 ax.spines[['top','right']].set_visible(False)
fig.align_xlabels()
save_vector(fig, Path(__file__).resolve().with_suffix(".pdf"))
