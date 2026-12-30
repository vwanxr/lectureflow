import bot as b
from pathlib import Path
b.owner='1'
calls=[]
sent=[]
files=[]
b.say=lambda *args: sent.append(args[0])
b.sendpdf=lambda blob,**kw: files.append(blob)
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
assert b.pending; b.finish('Мои записи.pdf')
assert 'Круговорот' in b.extract('x.pdf',files[0])
click('no')
assert len(calls)==1 and not b.session
b.handle(dict(message=message(src)))
assert b.pending; b.finish('Мои записи.pdf')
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
b.finish('Записи')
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
b.finish('Формулы')
assert 'Тема 2' in b.extract('x.pdf',files[-1]) and not b.pages
answers=[('length','bad'),('length','bad'),('stop','Верх'),('stop','Низ'),('stop','А < Б & В<END_OCR>')]
photo()
photo()
assert b.pages==['Верх\nНиз','А < Б & В']
button('pdf')
b.finish('Формулы')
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
def upload(blob,photo=False,filename=None):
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
b.finish('Формулы')
assert not b.pages and not b.originals
import fitz
with fitz.open(stream=files[-1],filetype='pdf') as doc:
    assert len(doc)==2 and all(p.get_images() for p in doc)
w=[]
try: b.transcript_pdf([r'$\unknowncommand{z}$'],w)
except b.equations.Invalid: pass
else: raise AssertionError()
b.model=lambda *_:'broken response'
assert b.review('А')[0]=='А'
print('Math preview, corrections, fallback, restore, navigation and PDF OK')

names=[]
def save(blob,photo=False,filename=None):
    if not photo: names.append(filename)
b.sendpdf=save
answers=[('stop','Квадрат x² + y² = 1.')]
photo()
button('pdf')
assert b.pending and not names
send(text='Математика 1.pdf')
assert names==['Математика 1.pdf'] and not b.pending
answers=[('stop',r'$$\begin{pmatrix}1&2\\3&4\end{pmatrix}$$')]
photo()
button('pdf')
def name_button(action):
    b.handle(dict(callback_query=dict(message=message(''),data=b.pending['key']+':'+action,id=2)))
name_button('return')
assert b.pages and not b.pending
button('pdf')
name_button('default')
assert names[-1]=='LectureFlow.pdf'
assert b.filename('Тест.PDF.pdf')=='Тест.pdf'
for eq in [r'\frac{a}{b}',r'\[\int_0^1 x^2\,dx\]',r'\(x^{12}\)',r'\begin{pmatrix}1&2\\3&4\end{pmatrix}',r'$$\sum_{k=1}^n k$$','a⁴ + b² = 0']:
    with fitz.open(stream=b.transcript_pdf([eq]),filetype='pdf') as doc:
        assert len(doc[0].get_images())==1,eq
print('Filename, default, back, real LaTeX rendering OK')

# Exercise actual model and Telegram payloads with offline HTTP fixtures.
import importlib
from unittest.mock import patch
importlib.reload(b)
b.owner='1'
b.env.update(CF_TOKEN='test',CF_ACCOUNT_ID='test')
items=b.json.loads(fake('JSON',src))
def reply(data):
    return b.io.BytesIO(b.json.dumps(data).encode())
def start_quiz():
    b.session.clear()
    b.session.update(key='demo',source=src)
def api(req,**kw):
    if 'cloudflare' in req.full_url:
        return reply(responses.pop(0))
    data=b.json.loads(req.data)
    if 'text' in data:
        if data['text'].startswith('1/5') and fail:
            fail.pop()
            raise TimeoutError()
        sent.append(data['text'])
    return reply(dict(result=True))
with patch.object(b.urllib.request,'urlopen',api):
    fail=[True]
    start_quiz()
    responses=[{'result':None},{'choices':[{'message':{'content':b.json.dumps(items)}}]}]
    click('yes')
    assert '/quiz' in sent[-1] and not responses
    send(text='/quiz')
    assert sent[-1].startswith('1/5')
    for n in range(5): click(str(n)+':1')
    assert '100%' in sent[-1]
    start_quiz()
    responses=[{'result':{'response':'[]'}},{}]
    click('yes')
    assert 'пять корректных' in sent[-1] and 'source' in b.session
    responses=[{'result':{'response':items}}]
    click('yes')
    assert sent[-1].startswith('1/5')
    start_quiz()
    responses=[{'result':{'choices':[{'message':{'content':b.json.dumps(items)}}]}}]
    click('yes')
    assert sent[-1].startswith('1/5')
print('Quiz fallback, Telegram retry and alternate AI formats OK')
def limited(req,**kw):
    if 'cloudflare' in req.full_url:
        raise b.urllib.error.HTTPError(req.full_url,429,'rate limited',{},None)
    return api(req,**kw)
with patch.object(b.urllib.request,'urlopen',limited):
    start_quiz()
    click('yes')
    assert 'ограничил' in sent[-1] and 'source' in b.session
print('Rate limit OK')

b.secret='test-secret'
def incoming(n,cmd,uid=1):
    raw=b.json.dumps(dict(update_id=n,message=dict(text=cmd,chat=dict(type='private',id=uid)))).encode()
    env=dict(REQUEST_METHOD='POST',PATH_INFO='/telegram',HTTP_X_TELEGRAM_BOT_API_SECRET_TOKEN=b.secret,CONTENT_LENGTH=len(raw))
    env['wsgi.input']=b.io.BytesIO(raw)
    with patch.object(b,'post',return_value={'message_id':22}) as send_call:
        response=b.app(env,lambda *a:None)[0]
        if response.startswith(b'{'): return b.json.loads(response)
        if not send_call.called: return None
        assert send_call.call_args.args[0].endswith('/sendMessage')
        return send_call.call_args.args[1]
assert 'LectureFlow' in incoming(11,'/start')['text']
assert 'OWNER_ID' in incoming(12,'/start',2)['text']
b.jobs.put('long task')
assert 'на связи' in incoming(13,'/start')['text']
assert 'ID' in incoming(14,'/id')['text']
b.jobs.get()
b.jobs.task_done()
assert b.app({'REQUEST_METHOD':'HEAD'},lambda *a:None)==[]
print('Fast commands OK')

def capture_named(blob,filename):
    with fitz.open(stream=blob,filetype='pdf') as doc:
        assert len(doc)==2
        assert doc.metadata['title']==filename[:-4]
        for page in doc:
            header=page.get_text(clip=fitz.Rect(0,0,page.rect.width,59))
            assert filename[:-4] in header.replace('\n',''),header
            assert 'Мои записи' not in header and '.pdf' not in header
b.sendpdf=capture_named
b.say=lambda *args: sent.append(args[0])
for title in ['Интегралы. Лекция 3.pdf','Ш'*80,'LectureFlow']:
    b.pages.extend(['Первая','Вторая'])
    send(text='/done')
    b.finish(title)
print('Named headers OK')

for n,cmd in enumerate(['старт',' Старт ','START','/start@LectureFlowBot','/start demo','/СТАРТ'],25):
    assert 'LectureFlow' in incoming(n,cmd)['text']
    assert incoming(n,cmd) is None
b.pending.update(key='demo')
assert b.quick_reply(dict(message=message('Старт'))) is None
assert 'назвать' in b.quick_reply(dict(message=message('/start')))['text']
b.pending.clear()
raw=b.json.dumps(dict(update_id=60,message=message('/start'))).encode()
env=dict(REQUEST_METHOD='POST',PATH_INFO='/telegram',HTTP_X_TELEGRAM_BOT_API_SECRET_TOKEN=b.secret,CONTENT_LENGTH=len(raw))
env['wsgi.input']=b.io.BytesIO(raw)
with patch.object(b,'post',side_effect=TimeoutError()):
    fallback=b.json.loads(b.app(env,lambda *a:None)[0])
    assert fallback['method']=='sendMessage' and 'LectureFlow' in fallback['text']
print('Start aliases and fallback OK')

def health():
    return b.json.loads(b.app(dict(REQUEST_METHOD='GET',PATH_INFO='/health'),lambda *a:None)[0])
attempts=[]
def retry(seconds):
    attempts.append(seconds)
    assert health()['telegram']=='retrying'
    assert 'LectureFlow' in incoming(71,'/start')['text']
with patch.object(b,'post',side_effect=[TimeoutError(),True,{'url':'https://example.invalid/telegram'}]):
    b.connect_telegram('https://example.invalid/telegram',wait=retry)
assert attempts==[2] and health()['telegram']=='ready'
assert set(health())=={'server','telegram','version'}
print('Non-blocking webhook retry OK')
