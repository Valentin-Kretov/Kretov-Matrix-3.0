from PIL import Image,ImageDraw
for size in [192,512]:
    n=size*3
    im=Image.new('RGB',(n,n),'#080e18')
    ctx=ImageDraw.Draw(im)
    v=[(.5,.12),(.83,.38),(.74,.76),(.5,.88),(.26,.76),(.17,.38),(.5,.55)]
    for i,j in [(0,1),(1,2),(2,3),(3,4),(4,5),(5,0),(0,6),(5,6),(1,6),(6,3),(4,6),(2,6)]:
        ctx.line([(v[k][0]*n,v[k][1]*n) for k in (i,j)],fill='#75ead9',width=int(.018*n))
    im.resize((size,size),Image.Resampling.LANCZOS).save(f'icon-{size}.png')
