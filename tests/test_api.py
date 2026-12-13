import base64, json, os, tempfile, threading, unittest
from http.client import HTTPConnection
from pathlib import Path

class ApiTests(unittest.TestCase):
    def setUp(self):
        from server import make_server
        self.temp=tempfile.TemporaryDirectory()
        self.server=make_server(Path(self.temp.name), 'test-password', port=0)
        self.thread=threading.Thread(target=self.server.serve_forever, daemon=True); self.thread.start()
        self.port=self.server.server_port
        self.cookie=''
        status, _, headers=self.req('POST','/api/login', {'password':'test-password'}, auth=False)
        self.assertEqual(status,200)
        self.cookie=headers['Set-Cookie'].split(';')[0]
    def tearDown(self):
        self.server.shutdown(); self.server.server_close(); self.thread.join(); self.temp.cleanup()
    def req(self, method, path, data=None, auth=True):
        c=HTTPConnection('127.0.0.1',self.port,timeout=5)
        headers={'Origin':f'http://127.0.0.1:{self.port}'}
        if auth and self.cookie: headers['Cookie']=self.cookie
        if data is not None: headers['Content-Type']='application/json'
        c.request(method,path,json.dumps(data).encode() if data is not None else None,headers)
        r=c.getresponse(); raw=r.read(); h=dict(r.getheaders()); status=r.status; c.close()
        return status, json.loads(raw) if h.get('Content-Type','').startswith('application/json') else raw,h
    def guest(self, name='Convidada Teste'):
        s,g,_=self.req('POST','/api/guests',{'name':name,'group':'Familia','limit':2}); self.assertEqual(s,201); return g
    def test_admin_requires_session(self):
        self.assertEqual(self.req('GET','/api/state',auth=False)[0],401)
    def test_event_persistence(self):
        self.assertEqual(self.req('PUT','/api/event',{'title':'Festa de 15 anos','date':'2027-06-20','time':'19:00','venue':'Salao','message':'Bem-vindos','budget':10000,'theme':'rose'})[0],200)
        self.assertEqual(self.req('GET','/api/state')[1]['event']['title'],'Festa de 15 anos')
    def test_guest_token_rsvp_limit_and_privacy(self):
        g=self.guest(); url='/api/invite/'+g['token']
        self.assertEqual(self.req('POST',url,{'status':'confirmed','count':3},auth=False)[0],400)
        self.assertEqual(self.req('POST',url,{'status':'confirmed','count':2},auth=False)[0],200)
        self.assertEqual(self.req('GET',url,auth=False)[1]['guest']['count'],2)
        self.assertNotIn('guests',self.req('GET',url,auth=False)[1])
        self.assertEqual(self.req('GET','/api/invite/invalid',auth=False)[0],404)
    def test_checkin_dedup(self):
        g=self.guest(); self.req('POST','/api/invite/'+g['token'],{'status':'confirmed','count':2},auth=False)
        self.assertEqual(self.req('POST','/api/checkin',{'id':g['id']})[0],200)
        self.assertEqual(self.req('POST','/api/checkin',{'id':g['id']})[0],409)
    def test_table_capacity(self):
        a=self.guest('A'); b=self.guest('B')
        s,t,_=self.req('POST','/api/tables',{'name':'Mesa 1','capacity':2}); self.assertEqual(s,201)
        self.assertEqual(self.req('POST','/api/seat',{'id':a['id'],'table_id':t['id']})[0],200)
        self.assertEqual(self.req('POST','/api/seat',{'id':b['id'],'table_id':t['id']})[0],409)
    def test_budget_uses_integer_cents(self):
        s,_,_=self.req('POST','/api/expenses',{'name':'Buffet','cents':123456,'paid':True}); self.assertEqual(s,201)
        self.assertEqual(self.req('GET','/api/state')[1]['expenses'][0]['cents'],123456)
    def test_upload_moderation(self):
        g=self.guest(); path='/api/invite/'+g['token']+'/media'
        png='iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aSyoAAAAASUVORK5CYII='
        self.assertEqual(self.req('POST',path,{'data':'data:image/png;base64,YWJj'},auth=False)[0],400)
        s,m,_=self.req('POST',path,{'data':'data:image/png;base64,'+png},auth=False); self.assertEqual(s,201)
        self.assertEqual(self.req('GET','/api/invite/'+g['token']+'/gallery',auth=False)[1],[])
        self.assertEqual(self.req('GET','/media/'+m['id'],auth=False)[0],401)
        self.assertEqual(self.req('POST','/api/moderate',{'id':m['id'],'status':'approved'})[0],200)
        self.assertEqual(len(self.req('GET','/api/invite/'+g['token']+'/gallery',auth=False)[1]),1)
    def test_cross_origin_denied(self):
        c=HTTPConnection('127.0.0.1',self.port,timeout=5); c.request('POST','/api/guests','{}',{'Origin':'https://example.org','Cookie':self.cookie,'Content-Type':'application/json'}); self.assertEqual(c.getresponse().status,403); c.close()

if __name__=='__main__': unittest.main()
