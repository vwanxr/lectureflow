import bot as b
from pathlib import Path
b.owner='1'
calls=[]
sent=[]
files=[]
b.say=lambda *args: sent.append(args[0])
b.sendpdf=files.append
b.tg=lambda *a,**k: None
src=Path('example.txt').read_text()
def fake(task,source):
    calls.append(task)
    if 'JSON' in task:
        return b.json.dumps([dict(q=str(i),a=['а','б','в'],i=1,why='Проверка') for i in range(5)])
    return '# Вода\n'+source+'\n[END]'
b.model=fake
def message(text):
    return dict(chat=dict(type='private',id=1),text=text)
def click(action):
    b.handle(dict(callback_query=dict(message=message(''),data=b.session['key']+':'+action,id=1)))
b.handle(dict(message=message(src)))
assert 'Круговорот' in b.extract('x.pdf',files[0])
click('no')
assert len(calls)==1 and not b.session
b.handle(dict(message=message(src)))
click('yes')
for j in range(5): click(f'{j}:1')
assert '100%' in sent[-1] and len(calls)==3
for s in ['',src*30]:
    try: b.getsource(message(s))
    except b.Problem: continue
    raise AssertionError()
b.model=lambda *a:'[]'
try: b.quiz(src)
except b.Problem: print('OK')
else: raise AssertionError()
b.model=fake
b.env.update(CF_TOKEN='test',CF_ACCOUNT_ID='test')
b.tg=lambda *a,**k:dict(file_path='sample')
def mock(url,**kw):
    if isinstance(url,str):
        return b.io.BytesIO(data)
    content=b.json.loads(url.data)['messages'][0]['content']
    assert content[1]['image_url']['url'].startswith('data:image/jpeg;base64,')
    return b.io.BytesIO(b.json.dumps(dict(choices=[dict(message=dict(content=ocr))])).encode())
b.urllib.request.urlopen=mock
def send(**kw):
    b.handle(dict(message=dict(chat=dict(type='private',id=1),**kw)))
ocr=src
for kind in ('JPEG','PNG'):
    buf=b.io.BytesIO()
    b.Image.new('RGB',(32,32)).save(buf,kind)
    data=buf.getvalue()
    if kind=='JPEG': send(photo=[dict(file_id='1',width=32,height=32)])
    else: send(document=dict(file_id='2',file_name='note.png'))
assert len(b.pages)==2
send(text='/undo')
assert len(b.pages)==1
ocr='[EMPTY]'
try: send(photo=[dict(file_id='1',width=32,height=32)])
except b.Problem: pass
else: raise AssertionError()
assert len(b.pages)==1
send(text='/done')
assert not b.pages and len(files)==3
click('no')
print('Photos OK')
