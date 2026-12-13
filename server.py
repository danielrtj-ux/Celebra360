"""Celebra360 local alpha. Bind only to loopback; do not deploy publicly."""
import argparse, base64, binascii, csv, datetime, hmac, html, io, json, os, re, secrets, sqlite3, sys, uuid, zipfile
from contextlib import contextmanager
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

PUBLIC=Path(__file__).resolve().parent/'public'
MAX_IMAGE=5*1024*1024
MAX_BODY=7*1024*1024
MAX_STORAGE=100*1024*1024  # local alpha, not the commercial plan
SCHEMA='''
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS event (id INTEGER PRIMARY KEY CHECK(id=1), title TEXT NOT NULL, date TEXT, time TEXT, venue TEXT, message TEXT, budget INTEGER NOT NULL, theme TEXT NOT NULL);
INSERT OR IGNORE INTO event VALUES(1,'15 anos da Isabela','2027-06-19','19:00','Espaco Jardim - Sinop, MT','Uma noite para guardar para sempre.',1500000,'rose');
CREATE TABLE IF NOT EXISTS tables (id TEXT PRIMARY KEY,name TEXT NOT NULL,capacity INTEGER NOT NULL CHECK(capacity>0));
CREATE TABLE IF NOT EXISTS guests(id TEXT PRIMARY KEY,name TEXT NOT NULL, family TEXT NOT NULL,token TEXT UNIQUE NOT NULL, max_count INTEGER NOT NULL CHECK(max_count>=1),status TEXT NOT NULL DEFAULT 'pending',count INTEGER NOT NULL DEFAULT 0,table_id TEXT REFERENCES tables(id),checked_at TEXT);
CREATE TABLE IF NOT EXISTS expenses(id TEXT PRIMARY KEY,name TEXT NOT NULL,cents INTEGER NOT NULL CHECK(cents>=0),paid INTEGER NOT NULL CHECK(paid IN(0,1)));
CREATE TABLE IF NOT EXISTS media(id TEXT PRIMARY KEY,guest_id TEXT REFERENCES guests(id),mime TEXT NOT NULL,size INTEGER NOT NULL,status TEXT NOT NULL DEFAULT 'pending',created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS tasks(id TEXT PRIMARY KEY,name TEXT NOT NULL,done INTEGER NOT NULL DEFAULT 0);
INSERT OR IGNORE INTO tasks VALUES('t1','Definir identidade visual',0),('t2','Fechar lista com o buffet',0),('t3','Organizar mesas e recepcao',0);
'''
# Additive migrations: old guest, table, media and expense records are preserved.
PLUS_SCHEMA="""
CREATE TABLE IF NOT EXISTS tickets(guest_id TEXT PRIMARY KEY REFERENCES guests(id), code TEXT UNIQUE NOT NULL);
INSERT OR IGNORE INTO tickets SELECT id, lower(hex(randomblob(24))) FROM guests;
CREATE TRIGGER IF NOT EXISTS guest_ticket AFTER INSERT ON guests BEGIN
 INSERT INTO tickets VALUES(new.id, lower(hex(randomblob(24))));
END;
CREATE TABLE IF NOT EXISTS design(id INTEGER PRIMARY KEY CHECK(id=1),monogram TEXT NOT NULL,subtitle TEXT NOT NULL,dress TEXT NOT NULL,schedule TEXT NOT NULL,parking TEXT NOT NULL,story TEXT NOT NULL,layout TEXT NOT NULL,accent TEXT NOT NULL);
INSERT OR IGNORE INTO design VALUES(1,'15','Uma noite especial','','','','','classic','default');
CREATE TABLE IF NOT EXISTS demo_plan(id INTEGER PRIMARY KEY CHECK(id=1),plan TEXT NOT NULL);
INSERT OR IGNORE INTO demo_plan VALUES(1,'free');
CREATE TABLE IF NOT EXISTS polls(id TEXT PRIMARY KEY,question TEXT NOT NULL,options TEXT NOT NULL,closed INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS votes(poll_id TEXT REFERENCES polls(id),guest_id TEXT REFERENCES guests(id),option INTEGER NOT NULL,PRIMARY KEY(poll_id,guest_id));
CREATE TABLE IF NOT EXISTS songs(id TEXT PRIMARY KEY,guest_id TEXT NOT NULL REFERENCES guests(id),title TEXT NOT NULL,artist TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'pending',created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS messages(id TEXT PRIMARY KEY,guest_id TEXT NOT NULL REFERENCES guests(id),text TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'pending',created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS gifts(id TEXT PRIMARY KEY,name TEXT NOT NULL,reserved_by TEXT REFERENCES guests(id));
CREATE TABLE IF NOT EXISTS missions(id TEXT PRIMARY KEY,title TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS mission_media(mission_id TEXT REFERENCES missions(id),media_id TEXT UNIQUE REFERENCES media(id),PRIMARY KEY(mission_id,media_id));
CREATE TABLE IF NOT EXISTS vendors(id TEXT PRIMARY KEY,name TEXT NOT NULL,category TEXT NOT NULL,contact TEXT NOT NULL,notes TEXT NOT NULL);
"""
THIRD_SCHEMA="""
CREATE TABLE IF NOT EXISTS event_controls(id INTEGER PRIMARY KEY CHECK(id=1),rsvp_open INTEGER NOT NULL DEFAULT 1,deadline TEXT NOT NULL DEFAULT '',uploads_open INTEGER NOT NULL DEFAULT 1,album_token TEXT UNIQUE NOT NULL,calendar_uid TEXT NOT NULL);
INSERT OR IGNORE INTO event_controls VALUES(1,1,'',1,lower(hex(randomblob(24))),lower(hex(randomblob(16))));
CREATE TABLE IF NOT EXISTS rsvp_questions(id TEXT PRIMARY KEY,prompt TEXT NOT NULL,required INTEGER NOT NULL CHECK(required IN (0,1)));
CREATE TABLE IF NOT EXISTS rsvp_answers(guest_id TEXT NOT NULL REFERENCES guests(id),question_id TEXT NOT NULL REFERENCES rsvp_questions(id),answer TEXT NOT NULL,PRIMARY KEY(guest_id,question_id));
"""
FOURTH_SCHEMA="""
CREATE TABLE IF NOT EXISTS site_sections(id INTEGER PRIMARY KEY CHECK(id=1),category TEXT NOT NULL,menu TEXT NOT NULL,travel TEXT NOT NULL,faq TEXT NOT NULL,tributes TEXT NOT NULL);
INSERT OR IGNORE INTO site_sections VALUES(1,'quinceanera','','','','');
CREATE TABLE IF NOT EXISTS site_versions(id TEXT PRIMARY KEY, payload TEXT NOT NULL, created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS publication(id INTEGER PRIMARY KEY CHECK(id=1), active_id TEXT REFERENCES site_versions(id));
INSERT OR IGNORE INTO publication VALUES(1,NULL);
CREATE TABLE IF NOT EXISTS media_reactions(media_id TEXT NOT NULL REFERENCES media(id),guest_id TEXT NOT NULL REFERENCES guests(id),PRIMARY KEY(media_id,guest_id));
CREATE TABLE IF NOT EXISTS media_reports(id TEXT PRIMARY KEY,media_id TEXT NOT NULL REFERENCES media(id),guest_id TEXT NOT NULL REFERENCES guests(id),reason TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'pending',created_at TEXT NOT NULL,UNIQUE(media_id,guest_id));
"""
FIFTH_SCHEMA="""
CREATE TABLE IF NOT EXISTS guest_members(id TEXT PRIMARY KEY,guest_id TEXT NOT NULL REFERENCES guests(id),name TEXT NOT NULL,position INTEGER NOT NULL,code TEXT UNIQUE NOT NULL,checked_at TEXT,UNIQUE(guest_id,position));
"""
# Additive planning metadata; the original expense and task tables remain authoritative.
SIXTH_SCHEMA="""
CREATE TABLE IF NOT EXISTS expense_details(expense_id TEXT PRIMARY KEY REFERENCES expenses(id), category TEXT NOT NULL, planned_cents INTEGER NOT NULL CHECK(planned_cents>=0), vendor_id TEXT REFERENCES vendors(id));
CREATE TABLE IF NOT EXISTS installments(id TEXT PRIMARY KEY, expense_id TEXT NOT NULL REFERENCES expenses(id), cents INTEGER NOT NULL CHECK(cents>0), due TEXT NOT NULL, paid INTEGER NOT NULL DEFAULT 0 CHECK(paid IN (0,1)));
CREATE INDEX IF NOT EXISTS installments_expense ON installments(expense_id);
CREATE TABLE IF NOT EXISTS task_details(task_id TEXT PRIMARY KEY REFERENCES tasks(id), due TEXT, owner TEXT NOT NULL, priority TEXT NOT NULL CHECK(priority IN ('low','normal','high')));
"""
# Demo scope: event time in Mato Grosso (UTC-04:00). Production uses an IANA timezone per event.
EVENT_TZ=datetime.timezone(datetime.timedelta(hours=-4))
PLANS={'free':(1,3,False),'essencial':(3,10,False),'completo':(20,50,True),'luxo':(50,100,True)}
class ApiError(Exception):
    def __init__(self,status,message): self.status=status; self.message=message

def new_id(): return uuid.uuid4().hex
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def string(d,key,limit=160,optional=False):
    s=d.get(key,'')
    if not isinstance(s,str) or len(s.strip())>limit or (not optional and not s.strip()): raise ApiError(400,f'Campo invalido: {key}')
    return s.strip()
def number(d,key,minval,maxval):
    v=d.get(key)
    if type(v) is not int or not minval<=v<=maxval: raise ApiError(400,f'Valor invalido: {key}')
    return v
def row(conn,sql,args=()):
    r=conn.execute(sql,args).fetchone()
    if not r: raise ApiError(404,'Registro nao encontrado.')
    return dict(r)
def rows(conn,sql,args=()): return [dict(r) for r in conn.execute(sql,args).fetchall()]
def reserved(g): return g['count'] if g['status']=='confirmed' else (0 if g['status']=='declined' else g['max_count'])
def capacity(conn,table_id,excluded=None):
    t=row(conn,'SELECT * FROM tables WHERE id=?',(table_id,))
    occupants=rows(conn,'SELECT * FROM guests WHERE table_id=? AND id!=?',(table_id,excluded or ''))
    return t['capacity']-sum(reserved(g) for g in occupants)
def guest_for(conn,token): return row(conn,'SELECT * FROM guests WHERE token=?',(token,))
def guest_members(c,g):return rows(c,'SELECT id,name,checked_at FROM guest_members WHERE guest_id=? ORDER BY position',(g['id'],))
def attendance(c,g):
    members=guest_members(c,g)
    return {'members':members,'checked_count':sum(1 for m in members if m['checked_at']) if members else (g['count'] if g['checked_at'] else 0)}
def safe_guest(c,g):return {**{k:g[k] for k in ('name','family','max_count','status','count','table_id','checked_at')},**attendance(c,g)}
def admin_guests(c):return [{**g,**attendance(c,g)} for g in rows(c,'SELECT * FROM guests ORDER BY name')]
def save_members(c,g,status,count,d):
    previous=guest_members(c,g)
    if status=='declined':
        if d.get('members') not in (None,[]):raise ApiError(400,'Recusa nao admite integrantes confirmados.')
        c.execute('DELETE FROM guest_members WHERE guest_id=?',(g['id'],));return
    if 'members' not in d:
        if previous:raise ApiError(400,'Informe os integrantes confirmados.')
        return
    names=d['members']
    if not isinstance(names,list) or len(names)!=count:raise ApiError(400,'Informe um nome para cada pessoa confirmada.')
    names=[string({'name':n},'name',120) for n in names]
    if [m['name'] for m in previous]==names:return
    c.execute('DELETE FROM guest_members WHERE guest_id=?',(g['id'],))
    c.executemany('INSERT INTO guest_members(id,guest_id,name,position,code) VALUES(?,?,?,?,?)',[(new_id(),g['id'],n,i,secrets.token_hex(24)) for i,n in enumerate(names)])

def read_image(value):
    if not isinstance(value,str): raise ApiError(400,'Imagem invalida.')
    m=re.fullmatch(r'data:(image/jpeg|image/png);base64,([A-Za-z0-9+/=]+)',value)
    if not m: raise ApiError(400,'Use JPEG ou PNG.')
    try: data=base64.b64decode(m.group(2),validate=True)
    except (ValueError,binascii.Error): raise ApiError(400,'Imagem invalida.')
    mime=m.group(1)
    valid=(data.startswith(b'\x89PNG\r\n\x1a\n') and data.endswith(b'IEND\xaeB`\x82')) if mime=='image/png' else (data.startswith(b'\xff\xd8\xff') and data.endswith(b'\xff\xd9'))
    if not valid or len(data)>MAX_IMAGE: raise ApiError(400,'Arquivo invalido ou acima de 5 MB.')
    # Decode the image, not just magic bytes. Reject huge/animated images before decoding.
    clean_image(data,mime)
    return mime,data

def clean_image(data,mime):
    from PIL import Image, ImageOps, UnidentifiedImageError
    try:
        with Image.open(io.BytesIO(data)) as im:
            if im.format != ('PNG' if mime=='image/png' else 'JPEG') or getattr(im,'n_frames',1)!=1 or im.width*im.height>24_000_000:
                raise ApiError(400,'Formato ou dimensoes da imagem invalidos.')
            im.load(); im=ImageOps.exif_transpose(im)
            im.thumbnail((1920,1920))
            clean=Image.new('RGBA' if mime=='image/png' else 'RGB',im.size)
            clean.paste(im.convert(clean.mode))
            out=io.BytesIO();clean.save(out,format='PNG' if mime=='image/png' else 'JPEG',**({} if mime=='image/png' else {'quality':88}))
            return out.getvalue()
    except (UnidentifiedImageError,OSError,ValueError,Image.DecompressionBombError) as exc:
        raise ApiError(400,'Imagem invalida.') from exc

def controls(c): return row(c,'SELECT * FROM event_controls WHERE id=1')
def accepting(c):
    x=controls(c);return bool(x['rsvp_open']) and (not x['deadline'] or datetime.datetime.now(EVENT_TZ).date().isoformat()<=x['deadline'])
def rsvp_state(c,guest_id=None):
    x=controls(c); q=rows(c,'SELECT * FROM rsvp_questions ORDER BY rowid')
    answers={}
    if guest_id is None:
        for a in rows(c,'SELECT * FROM rsvp_answers'):
            answers.setdefault(a['guest_id'],{})[a['question_id']]=a['answer']
    else:
        answers={a['question_id']:a['answer'] for a in rows(c,'SELECT question_id,answer FROM rsvp_answers WHERE guest_id=?',(guest_id,))}
    return {'questions':q,'answers':answers,'deadline':x['deadline'],'open':bool(x['rsvp_open']),'accepting':accepting(c)}
def save_answers(c,g,status,d):
    ans=d.get('answers',{})
    if not isinstance(ans,dict):raise ApiError(400,'Respostas invalidas.')
    questions={q['id']:q for q in rows(c,'SELECT * FROM rsvp_questions')}
    if set(ans)-set(questions):raise ApiError(400,'Pergunta invalida.')
    validated={}
    if status=='confirmed':
        for id,q in questions.items():
            value=string(ans,id,500,optional=not q['required'])
            if value:validated[id]=value
    c.execute('DELETE FROM rsvp_answers WHERE guest_id=?',(g['id'],))
    c.executemany('INSERT INTO rsvp_answers VALUES(?,?,?)',[(g['id'],id,v) for id,v in validated.items()])
def save_photo(c,root,data,guest_id=None,mission_id=None):
    if not controls(c)['uploads_open']:raise ApiError(409,'Envios de fotos pausados.')
    mime,blob=read_image(data)
    if c.execute('SELECT COALESCE(SUM(size),0) FROM media').fetchone()[0]+len(blob)>MAX_STORAGE:raise ApiError(409,'Limite de armazenamento da demonstracao atingido.')
    id=new_id();path=root/'media'/id
    # On local failure remove the uncommitted file; startup reconciliation is a production requirement.
    try:
        path.write_bytes(blob)
        c.execute('INSERT INTO media VALUES(?,?,?,?,?,?)',(id,guest_id,mime,len(blob),'pending',now()))
        if mission_id:c.execute('INSERT INTO mission_media VALUES(?,?)',(mission_id,id))
        c.commit()
    except Exception:
        path.unlink(missing_ok=True);raise
    return {'id':id,'status':'pending'}
def qr_data(value):
    try: import qrcode
    except ImportError: raise ApiError(503,'Instale requirements.txt para gerar o QR Code.')
    buf=io.BytesIO();qrcode.make(value).save(buf,format='PNG')
    return 'data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode()
def calendar_file(c):
    e=site_public(c)['event']; x=controls(c)
    def escape(v):return v.replace('\\','\\\\').replace('\r\n','\n').replace('\r','\n').replace('\n','\\n').replace(';','\\;').replace(',','\\,')
    start=datetime.datetime.fromisoformat(e['date']+'T'+e['time']).replace(tzinfo=EVENT_TZ).astimezone(datetime.timezone.utc)
    fmt=lambda v:v.strftime('%Y%m%dT%H%M%SZ')
    lines=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Celebra360//Local//PT-BR','CALSCALE:GREGORIAN','BEGIN:VEVENT','UID:'+x['calendar_uid']+'@celebra360.invalid','DTSTAMP:'+fmt(datetime.datetime.now(datetime.timezone.utc)),'DTSTART:'+fmt(start),'SUMMARY:'+escape(e['title']),'LOCATION:'+escape(e['venue']),'END:VEVENT','END:VCALENDAR']
    # RFC 5545 folding by UTF-8 octets, without splitting a code point.
    folded=[]
    for line in lines:
        part=''
        for char in line:
            if len((part+char).encode())>75:folded.append(part);part=' '
            part+=char
        folded.append(part)
    return ('\r\n'.join(folded)+'\r\n').encode()
def admin_third(c,path,method,d):
    if path=='/api/guest-import' and method=='POST':
        incoming=d.get('rows')
        if not isinstance(incoming,list) or not 1<=len(incoming)<=500:raise ApiError(400,'Informe 1 a 500 convites.')
        validated=[]
        for item in incoming:
            if not isinstance(item,dict):raise ApiError(400,'Linha invalida.')
            validated.append((string(item,'name'),string(item,'group',80,True),number(item,'limit',1,50)))
        seen={(g['name'].casefold(),g['family'].casefold(),g['max_count']) for g in rows(c,'SELECT name,family,max_count FROM guests')};created=0
        for name,group,limit in validated:
            key=(name.casefold(),group.casefold(),limit)
            if key in seen:continue
            c.execute('INSERT INTO guests(id,name,family,token,max_count) VALUES(?,?,?,?,?)',(new_id(),name,group,secrets.token_urlsafe(24),limit));seen.add(key);created+=1
        return 200,{'created':created,'skipped':len(validated)-created}
    if path=='/api/rsvp-settings' and method=='PUT':
        deadline=string(d,'deadline',10,True); enabled=d.get('open')
        if type(enabled) is not bool:raise ApiError(400,'Estado invalido.')
        if deadline:
            try:
                if datetime.date.fromisoformat(deadline).isoformat()!=deadline:raise ValueError()
            except ValueError:raise ApiError(400,'Prazo invalido.')
        c.execute('UPDATE event_controls SET rsvp_open=?,deadline=? WHERE id=1',(int(enabled),deadline));return 200,{'ok':True}
    if path=='/api/rsvp-questions' and method=='POST':
        required=d.get('required');prompt=string(d,'prompt',160)
        if type(required) is not bool:raise ApiError(400,'Obrigatoriedade invalida.')
        if c.execute('SELECT COUNT(*) FROM rsvp_questions').fetchone()[0]>=10:raise ApiError(409,'Limite local de perguntas atingido.')
        id=new_id();c.execute('INSERT INTO rsvp_questions VALUES(?,?,?)',(id,prompt,int(required)));return 201,{'id':id}
    if path=='/api/album-settings' and method=='PUT':
        enabled=d.get('open')
        if type(enabled) is not bool:raise ApiError(400,'Estado invalido.')
        c.execute('UPDATE event_controls SET uploads_open=? WHERE id=1',(int(enabled),));return 200,{'ok':True}
    if path=='/api/album-rotate' and method=='POST':
        c.execute('UPDATE event_controls SET album_token=? WHERE id=1',(secrets.token_hex(24),));return 200,{'ok':True}
    return None

def site_draft(c):
    return {'event':row(c,'SELECT title,date,time,venue,message,theme FROM event WHERE id=1'), 'design':design_for(c), 'sections':row(c,'SELECT category,menu,travel,faq,tributes FROM site_sections WHERE id=1')}
def active_version(c): return row(c,'SELECT active_id FROM publication WHERE id=1')['active_id']
def site_public(c):
    id=active_version(c)
    return json.loads(row(c,'SELECT payload FROM site_versions WHERE id=?',(id,))['payload']) if id else site_draft(c)
def publication_state(c):
    active=active_version(c); draft=site_draft(c)
    versions=[]
    for v in rows(c,'SELECT id,payload,created_at FROM site_versions ORDER BY rowid DESC'):
        versions.append({'id':v['id'],'created_at':v['created_at'],'title':json.loads(v['payload'])['event']['title']})
    return {'active_id':active,'dirty':bool(active and site_public(c)!=draft),'versions':versions,'sections':draft['sections']}
def admin_fourth(c,path,method,d):
    if path=='/api/site-sections' and method=='PUT':
        category=d.get('category')
        if category not in ('quinceanera','birthday','wedding','anniversary','graduation','corporate','other'):raise ApiError(400,'Categoria invalida.')
        fields=[string(d,k,2000,True) for k in ('menu','travel','faq','tributes')]
        c.execute('UPDATE site_sections SET category=?,menu=?,travel=?,faq=?,tributes=? WHERE id=1',(category,*fields));return 200,{'ok':True}
    if method!='POST':return None
    if path=='/api/publish':
        draft=site_draft(c); active=active_version(c)
        if active and draft==site_public(c):return 200,{'id':active,'unchanged':True}
        if c.execute('SELECT COUNT(*) FROM site_versions').fetchone()[0]>=100:raise ApiError(409,'Limite local de versoes atingido.')
        id=new_id();c.execute('INSERT INTO site_versions VALUES(?,?,?)',(id,json.dumps(draft,ensure_ascii=False),now()));c.execute('UPDATE publication SET active_id=? WHERE id=1',(id,));return 201,{'id':id}
    if path=='/api/publish-restore':
        v=json.loads(row(c,'SELECT payload FROM site_versions WHERE id=?',(string(d,'id',32),))['payload'])
        e=v['event'];c.execute('UPDATE event SET title=?,date=?,time=?,venue=?,message=?,theme=? WHERE id=1',tuple(e[k] for k in ('title','date','time','venue','message','theme')))
        design=v['design'];c.execute('UPDATE design SET monogram=?,subtitle=?,dress=?,schedule=?,parking=?,story=?,layout=?,accent=? WHERE id=1',tuple(design[k] for k in ('monogram','subtitle','dress','schedule','parking','story','layout','accent')))
        sections=v['sections'];c.execute('UPDATE site_sections SET category=?,menu=?,travel=?,faq=?,tributes=? WHERE id=1',tuple(sections[k] for k in ('category','menu','travel','faq','tributes')));return 200,{'ok':True}
    if path=='/api/invite-rotate':
        g=row(c,'SELECT id FROM guests WHERE id=?',(string(d,'id',32),));token=secrets.token_urlsafe(24)
        c.execute('UPDATE guests SET token=? WHERE id=?',(token,g['id']));c.execute('UPDATE tickets SET code=? WHERE guest_id=?',(secrets.token_hex(24),g['id']));c.execute('UPDATE guest_members SET code=lower(hex(randomblob(24))) WHERE guest_id=?',(g['id'],));return 200,{'token':token}
    if path=='/api/report-resolve':
        r=row(c,'SELECT * FROM media_reports WHERE id=?',(string(d,'id',32),));hide=d.get('hide')
        if type(hide) is not bool:raise ApiError(400,'Decisao invalida.')
        if r['status']!='pending':raise ApiError(409,'Denuncia ja revisada.')
        if hide:c.execute("UPDATE media SET status='rejected' WHERE id=?",(r['media_id'],))
        c.execute("UPDATE media_reports SET status='resolved' WHERE id=?",(r['id'],));return 200,{'ok':True}
    return None

def gallery_reactions(c,g,action,d):
    if action=='reaction' and g['status']!='confirmed':raise ApiError(403,'Confirme a presenca para participar.')
    m=row(c,"SELECT id FROM media WHERE id=? AND status='approved'",(string(d,'id',32),))
    if action=='reaction':
        liked=d.get('liked')
        if type(liked) is not bool:raise ApiError(400,'Reacao invalida.')
        if liked:c.execute('INSERT OR IGNORE INTO media_reactions VALUES(?,?)',(m['id'],g['id']))
        else:c.execute('DELETE FROM media_reactions WHERE media_id=? AND guest_id=?',(m['id'],g['id']))
        return 200,{'ok':True}
    reason=d.get('reason')
    if reason not in ('privacy','inappropriate','other'):raise ApiError(400,'Motivo invalido.')
    if c.execute('SELECT 1 FROM media_reports WHERE media_id=? AND guest_id=?',(m['id'],g['id'])).fetchone():raise ApiError(409,'Denuncia ja enviada.')
    id=new_id();c.execute('INSERT INTO media_reports VALUES(?,?,?,?,?,?)',(id,m['id'],g['id'],reason,'pending',now()));return 201,{'id':id}

def planning_date(d,key,optional=False):
    value=string(d,key,10,optional)
    if optional and not value:return None
    try:
        if datetime.date.fromisoformat(value).isoformat()!=value:raise ValueError()
    except ValueError:raise ApiError(400,'Data invalida.')
    return value

# Days before the event. Templates add missing tasks only; existing work is never overwritten.
CHECKLIST_TEMPLATES={
    'quinceanera': [('Definir identidade visual',90),('Contratar buffet e salao',120),('Escolher vestido e ensaio fotografico',90),('Definir valsa e homenagens',60),('Enviar convites',60),('Fechar lista com o buffet',15),('Organizar mesas e recepcao',7),('Testar QR e telao',1)],
    'birthday': [('Reservar local',60),('Definir cardapio',30),('Enviar convites',30),('Confirmar convidados',7),('Revisar preparativos',1)],
    'wedding': [('Reservar cerimonia e recepcao',180),('Contratar fornecedores',120),('Enviar convites',90),('Confirmar convidados',30),('Revisar roteiro',7)],
}

def planning_state(c):
    today=datetime.datetime.now(EVENT_TZ).date().isoformat()
    expenses=rows(c,"SELECT e.*, COALESCE(d.category,'Sem categoria') AS category, COALESCE(d.planned_cents,e.cents) AS planned_cents,d.vendor_id FROM expenses e LEFT JOIN expense_details d ON d.expense_id=e.id ORDER BY e.name,e.id")
    by_expense={}
    for i in rows(c,'SELECT * FROM installments ORDER BY due,id'):
        by_expense.setdefault(i['expense_id'],[]).append(i)
    totals=dict(committed_cents=0,paid_cents=0,outstanding_cents=0,overdue_cents=0,unallocated_due_cents=0,planned_categories_cents=0)
    categories={}
    for e in expenses:
        installments=by_expense.get(e['id'],[])
        e['installments']=installments
        paid=sum(i['cents'] for i in installments if i['paid']) if installments else (e['cents'] if e['paid'] else 0)
        overdue=sum(i['cents'] for i in installments if not i['paid'] and i['due']<today)
        e['paid_cents']=paid;e['outstanding_cents']=e['cents']-paid;e['overdue_cents']=overdue
        totals['committed_cents']+=e['cents'];totals['paid_cents']+=paid;totals['outstanding_cents']+=e['outstanding_cents'];totals['overdue_cents']+=overdue;totals['planned_categories_cents']+=e['planned_cents']
        if not installments:totals['unallocated_due_cents']+=e['outstanding_cents']
        cat=categories.setdefault(e['category'],dict(category=e['category'],planned_cents=0,committed_cents=0,paid_cents=0))
        cat['planned_cents']+=e['planned_cents'];cat['committed_cents']+=e['cents'];cat['paid_cents']+=paid
    totals['event_budget_cents']=row(c,'SELECT budget FROM event WHERE id=1')['budget']
    totals['available_cents']=totals['event_budget_cents']-totals['committed_cents']
    tasks=rows(c,"SELECT t.*,d.due,COALESCE(d.owner,'') AS owner,COALESCE(d.priority,'normal') AS priority FROM tasks t LEFT JOIN task_details d ON t.id=d.task_id ORDER BY t.done,d.due IS NULL,d.due,t.id")
    for t in tasks:t['overdue']=bool(not t['done'] and t['due'] and t['due']<today)
    return dict(as_of=today,expenses=expenses,totals=totals,categories=sorted(categories.values(),key=lambda x:x['category'].casefold()),tasks=tasks)

def planning_csv(c):
    # Protect against formulas, including fields with leading whitespace/control characters.
    def cell(value):
        value=str(value)
        return "'"+value if value.lstrip().startswith(('=','+','-','@')) or value.startswith(('\t','\r','\n')) else value
    out=io.StringIO(newline='');writer=csv.writer(out)
    writer.writerow(['despesa','categoria','parcela_centavos','vencimento','pago_centavos','saldo_centavos'])
    for e in planning_state(c)['expenses']:
        for i in e['installments'] or [dict(cents=e['cents'],paid=e['paid'],due='')]:
            paid=i['cents'] if i['paid'] else 0
            writer.writerow([cell(e['name']),cell(e['category']),i['cents'],i['due'],paid,i['cents']-paid])
    return out.getvalue().encode('utf-8-sig')

def admin_planning(c,path,method,d):
    if path=='/api/expense-details' and method=='PUT':
        e=row(c,'SELECT * FROM expenses WHERE id=?',(string(d,'id',32),))
        category=string(d,'category',80);planned=number(d,'planned_cents',0,1000000000)
        vendor=string(d,'vendor_id',32,True) or None
        if vendor:row(c,'SELECT id FROM vendors WHERE id=?',(vendor,))
        if 'installments' in d:
            values=d['installments']
            if not isinstance(values,list) or not 1<=len(values)<=60 or not all(isinstance(i,dict) for i in values):raise ApiError(400,'Informe 1 a 60 parcelas.')
            entries=[(number(i,'cents',1,1000000000),planning_date(i,'due')) for i in values]
            if sum(a for a,_ in entries)!=e['cents']:raise ApiError(400,'Soma das parcelas deve ser igual a despesa.')
            if e['paid'] or c.execute('SELECT 1 FROM installments WHERE expense_id=?',(e['id'],)).fetchone():raise ApiError(409,'Despesa paga ou parcelamento ja registrado.')
            c.executemany('INSERT INTO installments(id,expense_id,cents,due) VALUES(?,?,?,?)',[(new_id(),e['id'],a,b) for a,b in entries])
        c.execute('INSERT INTO expense_details VALUES(?,?,?,?) ON CONFLICT(expense_id) DO UPDATE SET category=excluded.category,planned_cents=excluded.planned_cents,vendor_id=excluded.vendor_id',(e['id'],category,planned,vendor))
        return 200,{'ok':True}
    if path=='/api/expense-payment' and method=='PUT':
        e=row(c,'SELECT * FROM expenses WHERE id=?',(string(d,'id',32),));paid=d.get('paid')
        if type(paid) is not bool:raise ApiError(400,'Status invalido.')
        if c.execute('SELECT 1 FROM installments WHERE expense_id=?',(e['id'],)).fetchone():raise ApiError(409,'Atualize o pagamento de cada parcela.')
        c.execute('UPDATE expenses SET paid=? WHERE id=?',(int(paid),e['id']));return 200,{'ok':True}
    if path=='/api/installment' and method=='PUT':
        i=row(c,'SELECT * FROM installments WHERE id=?',(string(d,'id',32),));paid=d.get('paid')
        if type(paid) is not bool:raise ApiError(400,'Status invalido.')
        c.execute('UPDATE installments SET paid=? WHERE id=?',(int(paid),i['id']))
        outstanding=c.execute('SELECT 1 FROM installments WHERE expense_id=? AND paid=0',(i['expense_id'],)).fetchone()
        c.execute('UPDATE expenses SET paid=? WHERE id=?',(int(not outstanding),i['expense_id']))
        return 200,{'ok':True}
    if path=='/api/task-details' and method=='PUT':
        t=row(c,'SELECT id FROM tasks WHERE id=?',(string(d,'id',32),));due=planning_date(d,'due',True);owner=string(d,'owner',160,True);priority=d.get('priority')
        if priority not in ('low','normal','high'):raise ApiError(400,'Prioridade invalida.')
        c.execute('INSERT INTO task_details VALUES(?,?,?,?) ON CONFLICT(task_id) DO UPDATE SET due=excluded.due,owner=excluded.owner,priority=excluded.priority',(t['id'],due,owner,priority));return 200,{'ok':True}
    if path=='/api/checklist-template' and method=='POST':
        kind=d.get('kind')
        if not isinstance(kind,str) or kind not in CHECKLIST_TEMPLATES:raise ApiError(400,'Modelo invalido.')
        event_date=datetime.date.fromisoformat(row(c,'SELECT date FROM event WHERE id=1')['date'])
        existing={t['name'].strip().casefold() for t in rows(c,'SELECT name FROM tasks')};created=0
        for name,days in CHECKLIST_TEMPLATES[kind]:
            if name.casefold() in existing:continue
            tid=new_id();due=datetime.date.fromordinal(max(1,event_date.toordinal()-days)).isoformat()
            c.execute('INSERT INTO tasks VALUES(?,?,0)',(tid,name));c.execute('INSERT INTO task_details VALUES(?,?,?,?)',(tid,due,'','normal'));existing.add(name.casefold());created+=1
        return 200,{'created':created}
    return None

def event_report(c):
    gs=rows(c,'SELECT id,status,count,max_count,checked_at FROM guests'); finance=planning_state(c)['totals']
    return {'event':row(c,'SELECT title,date FROM event WHERE id=1'),'generated_at':now(),
        'guests':{'invited_max_people':sum(g['max_count'] for g in gs),'confirmed_people':sum(g['count'] for g in gs if g['status']=='confirmed'),'pending_max_people':sum(g['max_count'] for g in gs if g['status']=='pending'),'declined_max_people':sum(g['max_count'] for g in gs if g['status']=='declined'),'checked_in_people':sum(attendance(c,g)['checked_count'] for g in gs)},
        'budget':{'planned_cents':finance['event_budget_cents'],'committed_cents':finance['committed_cents'],'paid_cents':finance['paid_cents']},
        'media':{x:c.execute('SELECT COUNT(*) FROM media WHERE status=?',(x,)).fetchone()[0] for x in ('approved','pending','rejected')},
        'participation':{'poll_votes':c.execute('SELECT COUNT(*) FROM votes').fetchone()[0],'approved_messages':c.execute("SELECT COUNT(*) FROM messages WHERE status='approved'").fetchone()[0],'photo_likes':c.execute("SELECT COUNT(*) FROM media_reactions JOIN media ON media.id=media_reactions.media_id WHERE media.status='approved'").fetchone()[0]}}

def memories_archive(c,root):
    site=site_public(c); e=site['event'];buf=io.BytesIO();pictures=[]
    with zipfile.ZipFile(buf,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for m in rows(c,"SELECT * FROM media WHERE status='approved' ORDER BY created_at,id"):
            file=root/'media'/m['id']
            if not file.is_file():raise ApiError(409,'Arquivo ausente; revise o album.')
            name='media/'+m['id']+('.png' if m['mime']=='image/png' else '.jpg')
            z.writestr(name,clean_image(file.read_bytes(),m['mime']));pictures.append('<img src="'+name+'" alt="Memoria aprovada" loading="lazy">')
        messages=''.join('<blockquote>'+html.escape(m['text'])+'</blockquote>' for m in rows(c,"SELECT text FROM messages WHERE status='approved' ORDER BY created_at"))
        title=html.escape(e['title']);description=html.escape(e['message'])
        document="""<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self'; style-src 'unsafe-inline'"><title>"""+title+'</title><style>body{margin:0 auto;max-width:900px;padding:32px;font:16px system-ui;color:#432b36;background:#fff8f4}h1{font:42px Georgia}img{width:100%;height:auto;border-radius:10px;display:block}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:16px}blockquote{margin:12px 0;padding:14px;background:#f5e8e4;white-space:pre-wrap}</style><h1>'+title+'</h1><p>'+description+'</p><h2>Memorias</h2><section>'+''.join(pictures)+'</section><h2>Recados</h2>'+messages+'<p>Recordacao privada. Compartilhe somente com autorizacao.</p></html>'
        z.writestr('index.html',document)
    return buf.getvalue()

def plan_for(c): return row(c,'SELECT plan FROM demo_plan WHERE id=1')['plan']
def design_for(c): return row(c,'SELECT monogram,subtitle,dress,schedule,parking,story,layout,accent FROM design WHERE id=1')
def polls_for(c,guest_id=None):
    result=rows(c,'SELECT * FROM polls ORDER BY rowid')
    for p in result:
        p['options']=json.loads(p['options']); p['counts']=[0]*len(p['options'])
        for v in rows(c,'SELECT option,COUNT(*) AS n FROM votes WHERE poll_id=? GROUP BY option',(p['id'],)): p['counts'][v['option']]=v['n']
        if guest_id:
            v=c.execute('SELECT option FROM votes WHERE poll_id=? AND guest_id=?',(p['id'],guest_id)).fetchone()
            p['my_vote']=v[0] if v else None
    return result
def plus_state(c):
    return {'design':design_for(c),'plan':plan_for(c),'polls':polls_for(c),'songs':rows(c,'SELECT songs.*,guests.name AS guest FROM songs JOIN guests ON guests.id=songs.guest_id ORDER BY songs.created_at'),'messages':rows(c,'SELECT messages.*,guests.name AS guest FROM messages JOIN guests ON guests.id=messages.guest_id ORDER BY messages.created_at DESC'),'gifts':rows(c,'SELECT gifts.*,guests.name AS guest FROM gifts LEFT JOIN guests ON guests.id=gifts.reserved_by ORDER BY gifts.rowid'),'missions':rows(c,"SELECT missions.*,(SELECT COUNT(DISTINCT media.guest_id) FROM mission_media JOIN media ON media.id=mission_media.media_id WHERE mission_media.mission_id=missions.id AND media.status='approved') AS completions FROM missions ORDER BY missions.rowid"),'vendors':rows(c,'SELECT * FROM vendors ORDER BY rowid')}
def public_experience(c,g):
    ms=rows(c,'SELECT * FROM missions ORDER BY rowid')
    for m in ms:
        statuses=[r[0] for r in c.execute('SELECT media.status FROM mission_media JOIN media ON media.id=mission_media.media_id WHERE mission_media.mission_id=? AND media.guest_id=?',(m['id'],g['id']))]
        m['status']='completed' if 'approved' in statuses else 'pending' if 'pending' in statuses else 'open'
    gifts=rows(c,'SELECT id,name,reserved_by FROM gifts ORDER BY rowid')
    for gift in gifts:
        owner=gift.pop('reserved_by'); gift['reserved']=bool(owner); gift['mine']=owner==g['id']
    site=site_public(c)
    return {'design':site['design'],'sections':site['sections'],'dj_enabled':PLANS[plan_for(c)][2],'polls':polls_for(c,g['id']),'missions':ms,'gifts':gifts,'messages':rows(c,"SELECT text FROM messages WHERE status='approved' ORDER BY created_at DESC LIMIT 100"),'table':row(c,'SELECT name FROM tables WHERE id=?',(g['table_id'],))['name'] if g['table_id'] else None}
def do_checkin(c,g):
    if guest_members(c,g):raise ApiError(409,'Use o ingresso individual de cada integrante.')
    if g['checked_at']: raise ApiError(409,'Entrada ja registrada.')
    if g['status']!='confirmed': raise ApiError(409,'Confirme a presenca antes do check-in.')
    c.execute('UPDATE guests SET checked_at=? WHERE id=?',(now(),g['id']))
    return {'ok':True,'name':g['name'],'count':g['count']}
def do_member_checkin(c,m):
    g=row(c,'SELECT * FROM guests WHERE id=?',(m['guest_id'],))
    if g['status']!='confirmed':raise ApiError(409,'Confirme a presenca antes do check-in.')
    if m['checked_at']:raise ApiError(409,'Entrada ja registrada.')
    checked=now();c.execute('UPDATE guest_members SET checked_at=? WHERE id=?',(checked,m['id']))
    n=attendance(c,g)['checked_count']
    if n==g['count']:c.execute('UPDATE guests SET checked_at=? WHERE id=?',(checked,g['id']))
    return {'ok':True,'name':m['name'],'count':1,'group_checked_count':n}
def ticket_for(c,g):
    if g['status']!='confirmed': raise ApiError(409,'Confirme a presenca para liberar o ingresso.')
    members=rows(c,'SELECT id,name,code,checked_at FROM guest_members WHERE guest_id=? ORDER BY position',(g['id'],))
    if members:
        for m in members:m['code']='C360M:'+m['code'];m['qr']=qr_data(m['code'])
        return {'kind':'individual','count':g['count'],'members':members}
    code='C360:'+row(c,'SELECT code FROM tickets WHERE guest_id=?',(g['id'],))['code']
    return {'kind':'group','code':code,'qr':qr_data(code),'count':g['count']}

def guest_plus(c,g,action,method,d):
    if action=='experience' and method=='GET': return 200,public_experience(c,g)
    if action=='ticket' and method=='GET': return 200,ticket_for(c,g)
    if method!='POST' or action not in ('vote','song','message','reserve'): raise ApiError(404,'Recurso nao encontrado.')
    if g['status']!='confirmed': raise ApiError(403,'Confirme a presenca para participar.')
    if action=='vote':
        p=row(c,'SELECT * FROM polls WHERE id=?',(string(d,'id',32),)); option=number(d,'option',0,len(json.loads(p['options']))-1)
        if p['closed'] or c.execute('SELECT 1 FROM votes WHERE poll_id=? AND guest_id=?',(p['id'],g['id'])).fetchone(): raise ApiError(409,'Enquete encerrada ou voto ja registrado.')
        c.execute('INSERT INTO votes VALUES(?,?,?)',(p['id'],g['id'],option)); return 200,{'ok':True}
    if action=='song':
        if not PLANS[plan_for(c)][2]: raise ApiError(403,'DJ disponivel no plano Completo ou Luxo (demonstracao).')
        if c.execute('SELECT COUNT(*) FROM songs WHERE guest_id=?',(g['id'],)).fetchone()[0]>=10: raise ApiError(409,'Limite local de pedidos atingido.')
        id=new_id(); c.execute('INSERT INTO songs VALUES(?,?,?,?,?,?)',(id,g['id'],string(d,'title'),string(d,'artist',160,True),'pending',now()));return 201,{'id':id}
    if action=='message':
        if c.execute('SELECT COUNT(*) FROM messages WHERE guest_id=?',(g['id'],)).fetchone()[0]>=10: raise ApiError(409,'Limite local de mensagens atingido.')
        id=new_id(); c.execute('INSERT INTO messages VALUES(?,?,?,?,?)',(id,g['id'],string(d,'text',500),'pending',now()));return 201,{'id':id}
    gift=row(c,'SELECT * FROM gifts WHERE id=?',(string(d,'id',32),)); reserve=d.get('reserve')
    if type(reserve) is not bool: raise ApiError(400,'Reserva invalida.')
    if reserve:
        if gift['reserved_by'] not in (None,g['id']): raise ApiError(409,'Presente ja reservado.')
        c.execute('UPDATE gifts SET reserved_by=? WHERE id=?',(g['id'],gift['id']))
    else:
        if gift['reserved_by']!=g['id']: raise ApiError(403,'Esta reserva nao pertence ao seu convite.')
        c.execute('UPDATE gifts SET reserved_by=NULL WHERE id=?',(gift['id'],))
    return 200,{'ok':True}

def admin_plus(c,path,method,d):
    if path=='/api/design' and method=='PUT':
        limits={'monogram':12,'subtitle':120,'dress':200,'schedule':1000,'parking':300,'story':2000}; values=[string(d,k,v,True) for k,v in limits.items()]; layout=d.get('layout'); accent=d.get('accent')
        if layout not in ('classic','editorial','minimal') or accent not in ('default','plum','gold','sage'): raise ApiError(400,'Estilo invalido.')
        c.execute('UPDATE design SET monogram=?,subtitle=?,dress=?,schedule=?,parking=?,story=?,layout=?,accent=? WHERE id=1',(*values,layout,accent));return 200,{'ok':True}
    if method!='POST': raise ApiError(404,'Recurso nao encontrado.')
    if path=='/api/qr-checkin':
        code=string(d,'code',80)
        if re.fullmatch('C360M:[a-f0-9]{48}',code):return 200,do_member_checkin(c,row(c,'SELECT * FROM guest_members WHERE code=?',(code[6:],)))
        if not re.fullmatch('C360:[a-f0-9]{48}',code): raise ApiError(404,'Ingresso invalido.')
        g=row(c,'SELECT guests.* FROM guests JOIN tickets ON tickets.guest_id=guests.id WHERE tickets.code=?',(code[5:],));return 200,do_checkin(c,g)
    if path=='/api/demo-plan':
        plan=d.get('plan')
        if not isinstance(plan,str) or plan not in PLANS: raise ApiError(400,'Plano invalido.')
        c.execute('UPDATE demo_plan SET plan=? WHERE id=1',(plan,));return 200,{'ok':True,'demo':True}
    if path=='/api/polls':
        if c.execute('SELECT COUNT(*) FROM polls WHERE closed=0').fetchone()[0]>=PLANS[plan_for(c)][0]: raise ApiError(409,'Limite de enquetes abertas do plano de demonstracao.')
        opts=d.get('options')
        if not isinstance(opts,list) or not 2<=len(opts)<=6: raise ApiError(400,'Informe 2 a 6 opcoes.')
        opts=[string({'option':o},'option',100) for o in opts]
        if len(set(o.casefold() for o in opts))!=len(opts): raise ApiError(400,'Opcoes duplicadas.')
        id=new_id();c.execute('INSERT INTO polls VALUES(?,?,?,0)',(id,string(d,'question',200),json.dumps(opts,ensure_ascii=False)));return 201,{'id':id}
    if path=='/api/poll-close':
        p=row(c,'SELECT id FROM polls WHERE id=?',(string(d,'id',32),));c.execute('UPDATE polls SET closed=1 WHERE id=?',(p['id'],));return 200,{'ok':True}
    if path in ('/api/song-status','/api/message-status'):
        table='songs' if path=='/api/song-status' else 'messages';status=d.get('status');id=string(d,'id',32)
        if status not in ('pending','approved','rejected'): raise ApiError(400,'Status invalido.')
        row(c,f'SELECT id FROM {table} WHERE id=?',(id,));c.execute(f'UPDATE {table} SET status=? WHERE id=?',(status,id));return 200,{'ok':True}
    if path=='/api/gifts':
        id=new_id();c.execute('INSERT INTO gifts VALUES(?,?,NULL)',(id,string(d,'name')));return 201,{'id':id}
    if path=='/api/missions':
        if c.execute('SELECT COUNT(*) FROM missions').fetchone()[0]>=PLANS[plan_for(c)][1]: raise ApiError(409,'Limite de missoes do plano de demonstracao.')
        id=new_id();c.execute('INSERT INTO missions VALUES(?,?)',(id,string(d,'title')));return 201,{'id':id}
    if path=='/api/vendors':
        id=new_id();c.execute('INSERT INTO vendors VALUES(?,?,?,?,?)',(id,string(d,'name'),string(d,'category',80),string(d,'contact',200,True),string(d,'notes',1000,True)));return 201,{'id':id}
    raise ApiError(404,'Recurso nao encontrado.')

def make_server(root:Path,password:str,port=8765,demo=False):
    root.mkdir(parents=True,exist_ok=True); (root/'media').mkdir(exist_ok=True)
    db=root/'event.sqlite3'
    @contextmanager
    def connect():
        c=sqlite3.connect(db,timeout=8); c.row_factory=sqlite3.Row; c.execute('PRAGMA foreign_keys=ON')
        try:
            with c: yield c
        finally: c.close()
    with connect() as c:
        c.executescript(SCHEMA)
        c.executescript(PLUS_SCHEMA)
        c.executescript(THIRD_SCHEMA)
        c.executescript(FOURTH_SCHEMA)
        c.executescript(FIFTH_SCHEMA)
        c.executescript(SIXTH_SCHEMA)
        if demo and not c.execute('SELECT 1 FROM guests LIMIT 1').fetchone():
            for name,family,n,status,count in [('Mariana Costa','Amigas',1,'confirmed',1),('Familia Almeida','Familia',4,'confirmed',4),('Beatriz Martins','Amigas',1,'confirmed',1),('Familia Ribeiro','Familia',3,'pending',0),('Ana Clara','Amigas',1,'pending',0),('Familia Ferreira','Familia',2,'declined',0)]:
                c.execute('INSERT INTO guests(id,name,family,token,max_count,status,count) VALUES(?,?,?,?,?,?,?)',(new_id(),name,family,secrets.token_urlsafe(24),n,status,count))
            for name,n in [('Mesa Jardim',8),('Mesa Estrelas',8),('Mesa Familia',10)]: c.execute('INSERT INTO tables VALUES(?,?,?)',(new_id(),name,n))
            for name,cents,paid in [('Buffet',750000,0),('Decoracao',250000,1),('Fotografia',150000,0)]: c.execute('INSERT INTO expenses VALUES(?,?,?,?)',(new_id(),name,cents,paid))
    session=secrets.token_urlsafe(32)
    class Handler(BaseHTTPRequestHandler):
        server_version='Celebra360-local'
        def log_message(self,*args): pass  # avoid tokens and personal information in logs
        def send(self,status,data,ctype='application/json; charset=utf-8',extra=None):
            if not isinstance(data,bytes): data=json.dumps(data,ensure_ascii=False).encode()
            self.send_response(status); self.send_header('Content-Type',ctype); self.send_header('Content-Length',str(len(data)))
            for k,v in {'Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer','X-Frame-Options':'DENY','Content-Security-Policy':"default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data: blob:; connect-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"}.items(): self.send_header(k,v)
            for k,v in (extra or {}).items(): self.send_header(k,v)
            self.end_headers(); self.wfile.write(data)
        def authenticated(self):
            try:
                c=SimpleCookie(); c.load(self.headers.get('Cookie','')); return hmac.compare_digest(c['celebra_session'].value,session)
            except (KeyError,ValueError): return False
        def body(self):
            if self.headers.get('Content-Type','').split(';')[0]!='application/json': raise ApiError(415,'Envie JSON.')
            try: n=int(self.headers.get('Content-Length','0'))
            except ValueError: raise ApiError(400,'Tamanho invalido.')
            if not 0<n<=MAX_BODY: raise ApiError(413,'Limite de tamanho excedido.')
            try: obj=json.loads(self.rfile.read(n))
            except (ValueError,UnicodeError): raise ApiError(400,'JSON invalido.')
            if not isinstance(obj,dict): raise ApiError(400,'Objeto JSON esperado.')
            return obj
        def file(self,m,shared=False):
            p=root/'media'/m['id']
            if not p.is_file(): raise ApiError(404,'Arquivo ausente.')
            blob=p.read_bytes()
            self.send(200,clean_image(blob,m['mime']) if shared else blob,m['mime'])
        def dispatch(self):
            port=self.server.server_port; host=self.headers.get('Host',''); method=self.command
            if host not in {f'127.0.0.1:{port}',f'localhost:{port}'}: raise ApiError(403,'Host nao autorizado.')
            path=urlsplit(self.path).path
            if method!='GET':
                if self.headers.get('Origin')!=f'http://{host}': raise ApiError(403,'Origem nao autorizada.')
                d=self.body()
            else: d={}
            if method=='GET' and path in ('/','/index.html','/app.js','/style.css'):
                file=PUBLIC/('index.html' if path=='/' else path[1:]); typ={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8'}[file.suffix]
                self.send(200,file.read_bytes(),typ); return
            if path=='/api/login' and method=='POST':
                if not isinstance(d.get('password'),str) or not hmac.compare_digest(d['password'],password): raise ApiError(401,'Senha incorreta.')
                self.send(200,{'ok':True},extra={'Set-Cookie':f'celebra_session={session}; HttpOnly; SameSite=Strict; Path=/'}); return
            if path=='/api/logout' and method=='POST':
                self.send(200,{'ok':True},extra={'Set-Cookie':'celebra_session=; HttpOnly; SameSite=Strict; Path=/; Max-Age=0'}); return
            invite=re.fullmatch(r'/api/invite/([A-Za-z0-9_-]{20,64})(?:/(media|gallery|experience|ticket|vote|song|message|reserve|calendar|reaction|report)(?:/([a-f0-9]{32}))?)?',path)
            if not invite and path.startswith('/api/invite/'): raise ApiError(404,'Convite nao encontrado.')
            album=re.fullmatch(r'/api/album-access/([a-f0-9]{48})',path)
            if not invite and not album and not self.authenticated(): raise ApiError(401,'Entre no painel para continuar.')
            with connect() as c:
                if method!='GET': c.execute('BEGIN IMMEDIATE')
                else: c.execute('BEGIN')
                if album:
                    x=controls(c)
                    if not hmac.compare_digest(album.group(1),x['album_token']):raise ApiError(404,'Link de album invalido ou revogado.')
                    if method=='GET':self.send(200,{'title':site_public(c)['event']['title'],'open':bool(x['uploads_open'])});return
                    if method=='POST':self.send(201,save_photo(c,root,d.get('data')));return
                    raise ApiError(404,'Recurso nao encontrado.')
                if invite:
                    token,action,mid=invite.groups(); g=guest_for(c,token)
                    if not action and method=='GET': result={'event':site_public(c)['event'],'guest':safe_guest(c,g),'rsvp':rsvp_state(c,g['id']),'uploads_open':bool(controls(c)['uploads_open'])}
                    elif not action and method=='POST':
                        if not accepting(c):raise ApiError(409,'Prazo de confirmacao encerrado.')
                        status=d.get('status'); count=number(d,'count',0,g['max_count'])
                        if status not in ('confirmed','declined') or (status=='confirmed' and count<1) or (status=='declined' and count!=0): raise ApiError(400,'Confirmacao invalida.')
                        if attendance(c,g)['checked_count']: raise ApiError(409,'Entrada registrada; fale com a organizacao.')
                        if g['table_id'] and count>capacity(c,g['table_id'],g['id']): raise ApiError(409,'Mesa sem lugares suficientes.')
                        save_answers(c,g,status,d)
                        save_members(c,g,status,count,d)
                        c.execute('UPDATE guests SET status=?,count=? WHERE id=?',(status,count,g['id'])); result={'ok':True}
                    elif action=='calendar' and method=='GET' and not mid:
                        self.send(200,calendar_file(c),'text/calendar; charset=utf-8',{'Content-Disposition':'attachment; filename=celebracao.ics'});return
                    elif action=='media' and method=='POST' and not mid:
                        mission_id=d.get('mission_id')
                        if mission_id is not None:
                            mission_id=string(d,'mission_id',32)
                            row(c,'SELECT id FROM missions WHERE id=?',(mission_id,))
                            if g['status']!='confirmed': raise ApiError(403,'Confirme a presenca para participar.')
                            if c.execute("SELECT 1 FROM mission_media JOIN media ON media.id=mission_media.media_id WHERE mission_id=? AND guest_id=? AND status IN ('pending','approved')",(mission_id,g['id'])).fetchone(): raise ApiError(409,'Missao ja enviada.')
                        result=save_photo(c,root,d.get('data'),g['id'],mission_id);self.send(201,result);return
                    elif action=='gallery' and method=='GET' and not mid:
                        result=rows(c,"SELECT id,mime,created_at FROM media WHERE status='approved' ORDER BY created_at DESC")
                        for m in result:
                            m['url']=f'/api/invite/{token}/media/{m["id"]}'
                            m['likes']=c.execute('SELECT COUNT(*) FROM media_reactions WHERE media_id=?',(m['id'],)).fetchone()[0]
                            m['liked']=bool(c.execute('SELECT 1 FROM media_reactions WHERE media_id=? AND guest_id=?',(m['id'],g['id'])).fetchone())
                    elif action=='media' and method=='GET' and mid:
                        self.file(row(c,"SELECT * FROM media WHERE id=? AND status='approved'",(mid,)),shared=True); return
                    elif not mid and action in ('reaction','report') and method=='POST':
                        status,result=gallery_reactions(c,g,action,d);c.commit();self.send(status,result);return
                    elif not mid and action in ('experience','ticket','vote','song','message','reserve'):
                        status,result=guest_plus(c,g,action,method,d); c.commit();self.send(status,result);return
                    else: raise ApiError(404,'Recurso nao encontrado.')
                elif path=='/api/state' and method=='GET':
                    result={'event':row(c,'SELECT * FROM event WHERE id=1'),'guests':admin_guests(c),'tables':rows(c,'SELECT * FROM tables ORDER BY name'),'expenses':rows(c,'SELECT * FROM expenses ORDER BY name'),'media':rows(c,'SELECT * FROM media ORDER BY created_at DESC'),'tasks':rows(c,'SELECT * FROM tasks ORDER BY id'),'plus':plus_state(c),'rsvp':rsvp_state(c),'album':{'open':bool(controls(c)['uploads_open'])},'publication':publication_state(c),'planning':planning_state(c),'media_reports':rows(c,'SELECT id,media_id,reason,status,created_at FROM media_reports ORDER BY created_at DESC')}
                elif path=='/api/planning' and method=='GET':
                    result=planning_state(c)
                elif path=='/api/planning.csv' and method=='GET':
                    self.send(200,planning_csv(c),'text/csv; charset=utf-8',{'Content-Disposition':'attachment; filename=celebra-financeiro.csv'});return
                elif path=='/api/event-report' and method=='GET':
                    result=event_report(c)
                elif path=='/api/memories.zip' and method=='GET':
                    self.send(200,memories_archive(c,root),'application/zip',{'Content-Disposition':'attachment; filename=celebra-memorias.zip'});return
                elif path=='/api/album-link' and method=='GET':
                    x=controls(c); url=f'http://{host}/#album={x["album_token"]}'
                    result={'token':x['album_token'],'url':url,'qr':qr_data(url),'open':bool(x['uploads_open'])}
                elif path=='/api/event' and method=='PUT':
                    title=string(d,'title'); date=string(d,'date',10); time=string(d,'time',5); venue=string(d,'venue',200); message=string(d,'message',1000,True); budget=number(d,'budget',0,1000000000); theme=d.get('theme')
                    try: datetime.date.fromisoformat(date); datetime.time.fromisoformat(time)
                    except ValueError: raise ApiError(400,'Data ou horario invalido.')
                    if theme not in ('rose','green','night'): raise ApiError(400,'Tema invalido.')
                    c.execute('UPDATE event SET title=?,date=?,time=?,venue=?,message=?,budget=?,theme=? WHERE id=1',(title,date,time,venue,message,budget,theme)); result={'ok':True}
                elif path=='/api/guests' and method=='POST':
                    gid=new_id(); token=secrets.token_urlsafe(24); c.execute('INSERT INTO guests(id,name,family,token,max_count) VALUES(?,?,?,?,?)',(gid,string(d,'name'),string(d,'group',80,True),token,number(d,'limit',1,50))); result=row(c,'SELECT * FROM guests WHERE id=?',(gid,)); c.commit(); self.send(201,result); return
                elif path=='/api/member-checkin' and method=='POST':
                    result=do_member_checkin(c,row(c,'SELECT * FROM guest_members WHERE id=?',(string(d,'id',32),)))
                elif path=='/api/checkin' and method=='POST':
                    g=row(c,'SELECT * FROM guests WHERE id=?',(string(d,'id',32),))
                    result=do_checkin(c,g)
                elif path=='/api/tables' and method=='POST':
                    tid=new_id(); c.execute('INSERT INTO tables VALUES(?,?,?)',(tid,string(d,'name'),number(d,'capacity',1,100))); result=row(c,'SELECT * FROM tables WHERE id=?',(tid,)); c.commit(); self.send(201,result); return
                elif path=='/api/seat' and method=='POST':
                    g=row(c,'SELECT * FROM guests WHERE id=?',(string(d,'id',32),)); tid=string(d,'table_id',32,True) or None
                    if tid and reserved(g)>capacity(c,tid,g['id']): raise ApiError(409,'Capacidade da mesa excedida.')
                    c.execute('UPDATE guests SET table_id=? WHERE id=?',(tid,g['id'])); result={'ok':True}
                elif path=='/api/expenses' and method=='POST':
                    eid=new_id(); paid=d.get('paid');
                    if type(paid) is not bool: raise ApiError(400,'Status de pagamento invalido.')
                    c.execute('INSERT INTO expenses VALUES(?,?,?,?)',(eid,string(d,'name'),number(d,'cents',0,1000000000),int(paid))); result=row(c,'SELECT * FROM expenses WHERE id=?',(eid,)); c.commit(); self.send(201,result); return
                elif path=='/api/tasks' and method=='POST':
                    tid=new_id(); c.execute('INSERT INTO tasks VALUES(?,?,0)',(tid,string(d,'name'))); result={'id':tid}; c.commit(); self.send(201,result); return
                elif path=='/api/task' and method=='PUT':
                    t=row(c,'SELECT * FROM tasks WHERE id=?',(string(d,'id',32),)); done=d.get('done')
                    if type(done) is not bool: raise ApiError(400,'Status invalido.')
                    c.execute('UPDATE tasks SET done=? WHERE id=?',(int(done),t['id'])); result={'ok':True}
                elif path=='/api/moderate' and method=='POST':
                    m=row(c,'SELECT * FROM media WHERE id=?',(string(d,'id',32),)); status=d.get('status')
                    if status not in ('approved','rejected','pending'): raise ApiError(400,'Status invalido.')
                    c.execute('UPDATE media SET status=? WHERE id=?',(status,m['id'])); result={'ok':True}
                elif re.fullmatch(r'/media/[a-f0-9]{32}',path) and method=='GET': self.file(row(c,'SELECT * FROM media WHERE id=?',(path.split('/')[-1],))); return
                elif path=='/api/album.zip' and method=='GET':
                    buf=io.BytesIO()
                    with zipfile.ZipFile(buf,'w',compression=zipfile.ZIP_STORED) as z:
                        for m in rows(c,"SELECT * FROM media WHERE status='approved' ORDER BY created_at,id"):
                            file=root/'media'/m['id']
                            if not file.is_file(): raise ApiError(409,'Arquivo ausente; revise o album.')
                            z.write(file,m['id']+('.png' if m['mime']=='image/png' else '.jpg'))
                    self.send(200,buf.getvalue(),'application/zip',{'Content-Disposition':'attachment; filename="celebra-album.zip"'});return
                else:
                    status,result=admin_planning(c,path,method,d) or admin_fourth(c,path,method,d) or admin_third(c,path,method,d) or admin_plus(c,path,method,d);c.commit();self.send(status,result);return
                c.commit()
                self.send(200,result)
        def run(self):
            try: self.dispatch()
            except ApiError as e: self.send(e.status,{'error':e.message})
            except (BrokenPipeError,ConnectionResetError): pass
            except Exception:
                self.send(500,{'error':'Falha interna. Verifique a operacao.'})
        do_GET=run; do_POST=run; do_PUT=run
    return ThreadingHTTPServer(('127.0.0.1',port),Handler)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description='Celebra360 alpha local'); ap.add_argument('--port',type=int,default=8765); ap.add_argument('--data',type=Path,default=Path(__file__).parent/'data'); ap.add_argument('--demo',action='store_true'); args=ap.parse_args()
    password=os.environ.get('CELEBRA_PASSWORD') or secrets.token_urlsafe(14)
    server=make_server(args.data,password,args.port,args.demo)
    print(f'Celebra360 local: http://127.0.0.1:{server.server_port}/',flush=True)
    if not os.environ.get('CELEBRA_PASSWORD'): print(f'Senha temporaria do painel: {password}',flush=True)
    print('Apenas demonstracao local. Nao publique nem use dados reais.',flush=True)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()
