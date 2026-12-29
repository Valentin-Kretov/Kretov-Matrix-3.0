"""Generate published tables and figure directly from measured logs."""
from pathlib import Path
import numpy as np, json,csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=Path('results')
def records(name):
    return [json.loads(x) for x in (p/name).read_text().splitlines()]
def med(name):
    a=np.loadtxt(p/(name+'.log'))
    assert np.isfinite(a).all() and len(a)==12
    return np.array([np.median(a[a[:,0]==n,:4],axis=0) for n in sorted(set(a[:,0]))])
series={name:med(name) for name in ['v12-512','v12-2','avx512','avx2']}
print('## Пропускная способность\n')
print('|Путь|Контекст BPE|Prefill, ток/с|Greedy, ток/с|RSS, МБ|\n|---|---:|---:|---:|---:|')
for name,data in series.items():
    for n,a,b,c in data:
        print(f'|{name}|{n:.0f}|{a:.0f}|{b:.1f}|{c*1024/1e6:.2f}|')
rows=list(csv.reader((p/'jit.tsv').read_text().splitlines(),delimiter='\t'))
assert len(rows)==90
pred=['Статика 12','Статика 18','Ближайший','Голосование 64','Локальный GPTQ']
def correct(group):
    return [sum(r[i]==r[1] for r in group) for i in range(2,7)]
print('\n## Выбор темы\n\n|Запросы|'+'|'.join(pred)+'|\n|---|---:|---:|---:|---:|---:|')
for name in ['base','new','all']:
    g=[x for x in rows if x[0]==name or name=='all']
    print('|'+name+'|'+'|'.join(f'{n}/{len(g)}' for n in correct(g))+'|')
timing=np.asarray([r[7:9] for r in rows],float)

print('\n## Задержка, мс\n\n|Этап|Медиана|p95|Максимум|\n|---|---:|---:|---:|')
for name,x in [('Top-64 и признаки',timing[:,0]),('Ridge + GPTQ и выбор',timing[:,1]-timing[:,0]),('Вместе',timing[:,1])]:
    print(f'|{name}|{np.median(x):.4f}|{np.percentile(x,95):.4f}|{max(x):.4f}|')
print('\n## Проверки качества\n\n|Длина|Один ключ|Два ключа|Переменные|Семантика|\n|---:|---:|---:|---:|---:|')
for r in records('unseen.jsonl'):
    print('|'+str(r['n'])+'|'+'|'.join(str(r['scores'][s])+'/5' for s in ['single','multi','tracking','semantic'])+'|')
for name,f in [('Близкие факты','audit.jsonl'),('Перестановки','extra.json')]:
    print(f"\n{name} — {records(f)[-1]['correct']}/25.")
print("\nСинтез по примерам —",sum(x['passed'] for x in records('functional.jsonl')),"из 8.")
print('\n## Побитовое сравнение тестовых выходов\n\n~~~text\n'+(p/'cross.log').read_text().strip()+'\n~~~')
algo=records('algo.jsonl')
print('\nАлгоритмический набор —',sum(r['passed'] for r in algo),'из',len(algo),', дополнительных входов',sum(len(r['inputs']['hidden']) for r in algo))
print('\n## Парные испытания на 10M · сохранённая серия, 256 шагов\n')
print('|Профиль|Версия|Prefill, ток/с|Greedy, ток/с|Пик, МБ|\n|---|---|---:|---:|---:|')
pairs=[]
for name in ['avx512','avx2']:
    a=np.loadtxt(p/('paired-'+name+'.log'),usecols=range(7))
    assert a.shape==(6,7) and np.all(a[:,5]==a[0,5])
    for i in [0,1]:
        b=a[i::2]
        print(f'|{name}|{12+i}|{np.median(b[:,1]):.0f}|{np.median(b[:,2]):.0f}|{max(b[:,3])*1024/1e6:.2f}|')
        pairs.append(b[:,2]/1000)
fig,axes=plt.subplots(2,2,figsize=(13.2,8.4))
fig.subplots_adjust(left=.075,right=.965,top=.84,bottom=.12,wspace=.24,hspace=.48)
fig.patch.set_facecolor('#f5f7fb')
fig.text(.063,.94,'PLEROMA-27 Ω    /    v13',size=22,weight='bold',color='#142e46')
fig.text(.063,.895,'AMD EPYC 9V74     •     один поток     /     BPE 8192     /     три запуска, медиана',size=12,color='#365475')
navy='#225786'
teal='#008577'
ticks=['65 K','1 M','4 M','10,48 M']
for a in axes.flat:
    a.spines[:].set_visible(False)
    a.tick_params(length=0,pad=7,colors='#29445a')
    a.grid(axis='y',color='#dfe6ee')
    a.set_axisbelow(True)
for i,(title,div) in enumerate([('Prefill   /   млн токенов в секунду',1e6),('Жадная генерация   /   тыс. токенов в секунду',1000),('Пиковый RSS процесса   /   МБ',1e6/1024)]):
    ax=axes.flat[i]
    for name,color in [('avx512',navy),('avx2',teal)]:
        raw=np.loadtxt(p/(name+'.log'))[:,i+1].reshape(4,3)/div
        x=np.arange(4)+(-.04 if color==navy else .04)
        ax.plot(x,np.median(raw,axis=1),'o-',color=color,lw=2.3,label='AVX-512' if color==navy else 'AVX2')
        ax.vlines(x,raw.min(1),raw.max(1),color=color,lw=2)
    ax.set_xticks(range(4),ticks)
    ax.set_title(title,loc='left',pad=11,weight='bold',fontsize=12)
    if i==1:
        ax.set_yscale('log')
        ax.set_yticks([50,100,250,500,1000],['50','100','250','500','1000'])
    else: ax.set_ylim(0,6.6 if i==0 else 28)
    ax.axhline([6,150,25][i],ls='--',lw=1.2,color='#cb5428')
    if i==0:ax.legend(frameon=False,ncol=2,loc='upper center',bbox_to_anchor=(.5,.9))
ax=axes.flat[3]
ax.set_title('10,48 M   /   парный тест, тыс. токенов в секунду',loc='left',pad=11,weight='bold',fontsize=12)
for i,b in enumerate(pairs):
    ax.bar(i,np.median(b),color=[navy,teal][i//2],alpha=.5 if i%2==0 else 1,width=.63)
    ax.text(i,np.median(b)+4,f'{np.median(b):.1f}',ha='center',color='#193952',weight='bold')
ax.set_ylim(0,max(map(np.median,pairs))*1.22)
ax.set_xticks(range(4),['v12 · 512','v13 · 512','v12 · AVX2','v13 · AVX2'])
fig.text(.065,.027,'Линии показывают диапазон трёх запусков v13. Пунктир — порог. Парный тест — отдельная серия по 256 шагов на версию.',color='#365475',size=10)
fig.savefig(p/'scaling.png',dpi=155)
