import ast,json,subprocess,time
from pathlib import Path
prompts=json.loads(Path('unseen.json').read_text())['python']
dev=subprocess.run(['./dev'],input='\n'.join(prompts)+'\n',text=True,capture_output=True,check=True)
ablation=dev.stdout.split('\n---\n')
for i,prompt in enumerate(prompts):
    header=prompt+'\n    '
    for mode in ('beam','sample','no_stack'):
        if mode=='no_stack':
            body=ablation[2*i+1]
        else:
            body=subprocess.check_output(['./pleroma','48','0' if mode=='beam' else '0.75'],input=header.encode()).decode(errors='replace')
        if mode=='beam':assert body==ablation[2*i]
        valid=False;refs=[];err=''
        try:
            tree=ast.parse(header+body)
            fn=tree.body[0]
            formal={a.arg for a in fn.args.args}
            refs=sorted({n.id for n in ast.walk(fn) if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Load)}&formal)
            valid=True
        except (SyntaxError,ValueError) as e:
            err=str(e)
        print(json.dumps(dict(mode=mode,code=header+body,valid=valid,arguments=refs,error=err)),flush=True)
