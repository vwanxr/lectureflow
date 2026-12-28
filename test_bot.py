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
    if "END_REVIEW" in task: return "END_REVIEW"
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
    assert content[0]['image_url']['url'].startswith('data:image/jpeg;base64,')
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
def staged(url,**kw):
    if isinstance(url,str): return b.io.BytesIO(data)
    reason,txt=answers.pop(0)
    return b.io.BytesIO(b.json.dumps(dict(choices=[dict(finish_reason=reason,message=dict(content=txt))])).encode())
b.urllib.request.urlopen=staged
def photo():
    send(photo=[dict(file_id='1',width=32,height=32)])
def button(action):
    b.handle(dict(callback_query=dict(message=message(''),data=b.revision+':'+action,id=1)))
answers=[('length','обрыв'),('stop','Тема 1')]
photo()
assert b.pages==['Тема 1']
button('edit')
send(text='Тема 2')
button('pdf')
assert 'Тема 2' in b.extract('x.pdf',files[-1]) and not b.pages
answers=[('length','bad'),('length','bad'),('stop','Верх'),('stop','Низ'),('stop','А < Б & В<END_OCR>')]
photo()
photo()
assert b.pages==['Верх\nНиз','А < Б & В']
button('pdf')
result=b.extract('x.pdf',files[-1])
assert result.index('Верх') < result.index('Низ') < result.index('А < Б & В') and 'bad' not in result
assert len(b.PdfReader(b.io.BytesIO(files[-1])).pages)==2
answers=[('length','bad'),('length','bad'),('length','bad')]
try: photo()
except b.Problem: pass
else: raise AssertionError()
assert not b.pages
print('Retry, split, edit, short and multi-page PDF OK')

# OCR -> semantic correction -> formatted preview -> recover original -> PDF
photos=[]
def upload(blob,photo=False):
    (photos if photo else files).append(blob)
b.sendpdf=upload
def check(task,source):
    return 'FIX|$2+2=5$|$2+2=4$|Ошибка сложения\nEND_REVIEW'
b.model=check
answers=[('stop','Сумма $2+2=5$'),('stop',r'$$\sqrt{9}=3$$')]
photo()
assert b.pages==['Сумма $2+2=4$'] and photos[0].startswith(b'\x89PNG')
button('changes')
button('restore')
assert b.pages==['Сумма $2+2=5$']
button('apply')
photo()
button('prev')
assert b.at==0
button('edit')
send(text=r'$$\frac{1}{2}+\frac{1}{2}=1$$')
button('next')
assert b.at==1
button('pdf')
assert not b.pages and not b.originals
import fitz
with fitz.open(stream=files[-1],filetype='pdf') as doc:
    assert len(doc)==2 and all(p.get_images() for p in doc)
w=[]
b.transcript_pdf([r'$\unknowncommand{z}$'],w)
assert w
b.model=lambda *_:'broken response'
assert b.review('А')[0]=='А'
print('Math preview, corrections, fallback, restore, navigation and PDF OK')
