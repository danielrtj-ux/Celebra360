"""Celebra360 local alpha. Bind only to loopback; do not deploy publicly."""
import argparse, base64, binascii, datetime, hmac, json, os, re, secrets, sqlite3, sys, uuid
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
def safe_guest(g): return {k:g[k] for k in ('name','family','max_count','status','count','table_id','checked_at')}
def read_image(value):
    if not isinstance(value,str): raise ApiError(400,'Imagem invalida.')
    m=re.fullmatch(r'data:(image/jpeg|image/png);base64,([A-Za-z0-9+/=]+)',value)
    if not m: raise ApiError(400,'Use JPEG ou PNG.')
    try: data=base64.b64decode(m.group(2),validate=True)
    except (ValueError,binascii.Error): raise ApiError(400,'Imagem invalida.')
    mime=m.group(1)
    valid=(data.startswith(b'\x89PNG\r\n\x1a\n') and data.endswith(b'IEND\xaeB`\x82')) if mime=='image/png' else (data.startswith(b'\xff\xd8\xff') and data.endswith(b'\xff\xd9'))
    if not valid or len(data)>MAX_IMAGE: raise ApiError(400,'Arquivo invalido ou acima de 5 MB.')
    return mime,data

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
        def file(self,m):
            p=root/'media'/m['id']
            if not p.is_file(): raise ApiError(404,'Arquivo ausente.')
            self.send(200,p.read_bytes(),m['mime'])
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
            invite=re.fullmatch(r'/api/invite/([A-Za-z0-9_-]{20,64})(?:/(media|gallery)(?:/([a-f0-9]{32}))?)?',path)
            if not invite and path.startswith('/api/invite/'): raise ApiError(404,'Convite nao encontrado.')
            if not invite and not self.authenticated(): raise ApiError(401,'Entre no painel para continuar.')
            with connect() as c:
                if method!='GET': c.execute('BEGIN IMMEDIATE')
                if invite:
                    token,action,mid=invite.groups(); g=guest_for(c,token)
                    if not action and method=='GET': result={'event':row(c,'SELECT title,date,time,venue,message,theme FROM event WHERE id=1'),'guest':safe_guest(g)}
                    elif not action and method=='POST':
                        status=d.get('status'); count=number(d,'count',0,g['max_count'])
                        if status not in ('confirmed','declined') or (status=='confirmed' and count<1) or (status=='declined' and count!=0): raise ApiError(400,'Confirmacao invalida.')
                        if g['checked_at']: raise ApiError(409,'Entrada registrada; fale com a organizacao.')
                        if g['table_id'] and count>capacity(c,g['table_id'],g['id']): raise ApiError(409,'Mesa sem lugares suficientes.')
                        c.execute('UPDATE guests SET status=?,count=? WHERE id=?',(status,count,g['id'])); result={'ok':True}
                    elif action=='media' and method=='POST' and not mid:
                        mime,blob=read_image(d.get('data'))
                        if c.execute('SELECT COALESCE(SUM(size),0) FROM media').fetchone()[0]+len(blob)>MAX_STORAGE: raise ApiError(409,'Limite de armazenamento da demonstracao atingido.')
                        mid=new_id(); (root/'media'/mid).write_bytes(blob)
                        c.execute('INSERT INTO media VALUES(?,?,?,?,?,?)',(mid,g['id'],mime,len(blob),'pending',now())); result={'id':mid,'status':'pending'}
                        c.commit(); self.send(201,result); return
                    elif action=='gallery' and method=='GET' and not mid:
                        result=rows(c,"SELECT id,mime,created_at FROM media WHERE status='approved' ORDER BY created_at DESC")
                        for m in result: m['url']=f'/api/invite/{token}/media/{m["id"]}'
                    elif action=='media' and method=='GET' and mid:
                        self.file(row(c,"SELECT * FROM media WHERE id=? AND status='approved'",(mid,))); return
                    else: raise ApiError(404,'Recurso nao encontrado.')
                elif path=='/api/state' and method=='GET':
                    result={'event':row(c,'SELECT * FROM event WHERE id=1'),'guests':rows(c,'SELECT * FROM guests ORDER BY name'),'tables':rows(c,'SELECT * FROM tables ORDER BY name'),'expenses':rows(c,'SELECT * FROM expenses ORDER BY name'),'media':rows(c,'SELECT * FROM media ORDER BY created_at DESC'),'tasks':rows(c,'SELECT * FROM tasks ORDER BY id')}
                elif path=='/api/event' and method=='PUT':
                    title=string(d,'title'); date=string(d,'date',10); time=string(d,'time',5); venue=string(d,'venue',200); message=string(d,'message',1000,True); budget=number(d,'budget',0,1000000000); theme=d.get('theme')
                    try: datetime.date.fromisoformat(date); datetime.time.fromisoformat(time)
                    except ValueError: raise ApiError(400,'Data ou horario invalido.')
                    if theme not in ('rose','green','night'): raise ApiError(400,'Tema invalido.')
                    c.execute('UPDATE event SET title=?,date=?,time=?,venue=?,message=?,budget=?,theme=? WHERE id=1',(title,date,time,venue,message,budget,theme)); result={'ok':True}
                elif path=='/api/guests' and method=='POST':
                    gid=new_id(); token=secrets.token_urlsafe(24); c.execute('INSERT INTO guests(id,name,family,token,max_count) VALUES(?,?,?,?,?)',(gid,string(d,'name'),string(d,'group',80,True),token,number(d,'limit',1,50))); result=row(c,'SELECT * FROM guests WHERE id=?',(gid,)); c.commit(); self.send(201,result); return
                elif path=='/api/checkin' and method=='POST':
                    g=row(c,'SELECT * FROM guests WHERE id=?',(string(d,'id',32),))
                    if g['checked_at']: raise ApiError(409,'Entrada ja registrada.')
                    if g['status']!='confirmed': raise ApiError(409,'Confirme a presenca antes do check-in.')
                    c.execute('UPDATE guests SET checked_at=? WHERE id=?',(now(),g['id'])); result={'ok':True}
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
                else: raise ApiError(404,'Recurso nao encontrado.')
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
