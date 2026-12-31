from pathlib import Path
import matplotlib.pyplot as plt
from mpl_hebrew import setup_hebrew_mpl, heb, save_vector, NAVY, BURGUNDY, OCHRE, SLATE
import numpy as np
setup_hebrew_mpl()
fig,ax=plt.subplots(figsize=(5.7,2.15))
eta=np.linspace(0,.30,150)
for sign,clr,name in [(1,BURGUNDY,heb('פרמיונים')),(0,SLATE,heb('גז קלאסי')),(-1,NAVY,heb('בוזונים'))]:
    y=1+sign*eta/2**2.5
    ax.plot(eta,y,color=clr,lw=2,ls='-' if sign else '--')
    ax.text(.315,y[-1],name,color=clr,va='center')
ax.set(xlim=(0,.4),ylim=(.935,1.065),xticks=[0,.1,.2,.3],yticks=[.95,1,1.05],
       ylabel=r'$PV/(Nk_BT)$',xlabel=r'$\eta=\rho\Lambda_T^3$')
ax.spines[['top','right']].set_visible(False)
ax.spines['bottom'].set_bounds(0,.3)
ax.grid(axis='y',alpha=.14)
save_vector(fig,Path(__file__).resolve().with_suffix('.pdf'))
