"""Rota ve yumuşatılmış rotayı yan yana göster; rapor için PNG üret."""
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle


def _zemin(ax,engeller,baslangic,hedef,genislik,yukseklik):
    ax.set_facecolor('#faf9f5')
    for x,y in engeller:
        ax.add_patch(Rectangle((x-.5,y-.5),1,1,alpha=.7,color='#45575f'))
    ax.scatter(*baslangic,c='#255f74',s=100,zorder=6,label='Baslangic')
    ax.scatter(*hedef,c='#132c38',s=100,zorder=6,label='Hedef')
    ax.set(xlim=(-.5,genislik-.5),ylim=(-.5,yukseklik-.5))
    ax.set_xticks(range(0,genislik,2))
    ax.set_yticks(range(0,yukseklik,2))
    ax.grid(alpha=.25)
    ax.set_aspect('equal')


def goster(senaryo,sonuclar,engeller,baslangic,hedef,w,h,dosya):
    fig,axs=plt.subplots(1,len(sonuclar),figsize=(6*len(sonuclar),6),squeeze=False)
    for ax,(ad,veri) in zip(axs[0],sonuclar.items()):
        _zemin(ax,engeller,baslangic,hedef,w,h)
        rota=veri['rota']
        if rota:
            ax.plot([p[0] for p in rota],[p[1] for p in rota],
                    '--',color='#a45136',lw=3,label='Ham rota')
        yumusak=veri['yumusak']
        if yumusak:
            ax.plot([p[0] for p in yumusak],[p[1] for p in yumusak],
                    color='#255f74',lw=2,label='Bezier rota')
        ax.set_title(f'{ad} | {veri["hucre"]} hucre\n{veri["durum"]}',fontsize=11)
        ax.legend(fontsize=8,loc='best')
    fig.suptitle(f'Senaryo: {senaryo}',fontsize=13)
    fig.tight_layout()
    fig.savefig(dosya,dpi=180,bbox_inches='tight')
    plt.show()


def goster_alternatif(senaryo, engeller, eski_rota, eski_yumusak, aday,
                      baslangic, hedef, w, h, dosya):
    """Mevcut plan ve otomatik bulunan adayi ayri gorsellestir."""
    fig, ax = plt.subplots(figsize=(8, 8))
    _zemin(ax, engeller, baslangic, hedef, w, h)
    if eski_yumusak:
        ax.plot([p[0] for p in eski_yumusak], [p[1] for p in eski_yumusak],
                '--', color='#ae6046', lw=3, label='Ilk yumusatilmis rota')
    elif eski_rota:
        ax.plot([p[0] for p in eski_rota], [p[1] for p in eski_rota],
                '--', color='#ae6046', lw=3, label='Ilk ham rota')
    rota = aday['yumusak']
    ax.plot([p[0] for p in rota], [p[1] for p in rota],
            color='#255f74', lw=2.5, label='Otomatik aday')
    ax.set_title(f'Otomatik alternatif - {senaryo}')
    ax.legend(fontsize=9)
    fig.tight_layout()
    fig.savefig(dosya, dpi=180, bbox_inches='tight')
    plt.show()
