import base64, io, unittest, zipfile, threading
import test_api

class Alpha02Tests(unittest.TestCase):
    setUp=test_api.ApiTests.setUp
    tearDown=test_api.ApiTests.tearDown
    req=test_api.ApiTests.req
    guest=test_api.ApiTests.guest
    def confirmed(self,name='Convidado novo'):
        g=self.guest(name); p='/api/invite/'+g['token']
        self.assertEqual(self.req('POST',p,{'status':'confirmed','count':2},False)[0],200)
        return g,p
    def test_ticket_requires_confirmation_and_scan_requires_admin(self):
        g=self.guest(); p='/api/invite/'+g['token']
        self.assertEqual(self.req('GET',p+'/ticket',auth=False)[0],409)
        self.req('POST',p,{'status':'confirmed','count':2},False)
        s,t,_=self.req('GET',p+'/ticket',auth=False); self.assertEqual(s,200)
        self.assertNotIn(g['token'],t['code']); self.assertTrue(base64.b64decode(t['qr'].split(',')[1]).startswith(b'\x89PNG'))
        self.assertEqual(self.req('POST','/api/qr-checkin',{'code':t['code']},False)[0],401)
        self.assertEqual(self.req('POST','/api/qr-checkin',{'code':'C360:invalid'})[0],404)
        self.assertEqual(self.req('POST','/api/qr-checkin',{'code':t['code']})[0],200)
        self.assertEqual(self.req('POST','/api/qr-checkin',{'code':t['code']})[0],409)
        self.assertEqual(self.req('POST','/api/checkin',{'id':g['id']})[0],409)
    def test_concurrent_ticket_scan(self):
        _,p=self.confirmed(); t=self.req('GET',p+'/ticket',auth=False)[1]
        statuses=[]; ts=[threading.Thread(target=lambda:statuses.append(self.req('POST','/api/qr-checkin',{'code':t['code']})[0])) for _ in range(2)]
        for x in ts:x.start()
        for x in ts:x.join()
        self.assertEqual(sorted(statuses),[200,409])
    def test_editor_fields_persist_without_admin_leak(self):
        _,p=self.confirmed()
        d={'monogram':'I','subtitle':'Uma noite especial','dress':'Social','schedule':'19h - recepcao','parking':'Entrada lateral','story':'Uma historia','layout':'editorial','accent':'plum'}
        self.assertEqual(self.req('PUT','/api/design',d)[0],200)
        ex=self.req('GET',p+'/experience',auth=False)[1];self.assertEqual(ex['design'],d);self.assertNotIn('vendors',ex)
        self.assertEqual(self.req('PUT','/api/design',{**d,'accent':'<script>'})[0],400)
    def test_poll_vote_unique_and_closed(self):
        _,p=self.confirmed(); _,q=self.confirmed('Outro')
        s,poll,_=self.req('POST','/api/polls',{'question':'Qual cor?', 'options':['Azul','Verde']});self.assertEqual(s,201)
        pid=poll['id']; self.assertEqual(self.req('POST',p+'/vote',{'id':pid,'option':9},False)[0],400)
        self.assertEqual(self.req('POST',p+'/vote',{'id':pid,'option':0},False)[0],200)
        self.assertEqual(self.req('POST',p+'/vote',{'id':pid,'option':1},False)[0],409)
        self.assertEqual(self.req('POST',q+'/vote',{'id':pid,'option':1},False)[0],200)
        self.assertEqual(self.req('GET','/api/state')[1]['plus']['polls'][0]['counts'],[1,1])
        self.assertEqual(self.req('POST','/api/poll-close',{'id':pid})[0],200)
        self.assertEqual(self.req('POST',p+'/vote',{'id':pid,'option':0},False)[0],409)
    def test_plan_is_demo_and_gate_server_side(self):
        _,p=self.confirmed()
        self.assertEqual(self.req('POST',p+'/song',{'title':'Musica','artist':'Artista'},False)[0],403)
        self.assertEqual(self.req('POST','/api/demo-plan',{'plan':'completo'},False)[0],401)
        self.assertEqual(self.req('POST','/api/demo-plan',{'plan':'completo'})[0],200)
        self.assertEqual(self.req('POST',p+'/song',{'title':'Musica','artist':'Artista'},False)[0],201)
        s=self.req('GET','/api/state')[1]['plus'];self.assertEqual(s['plan'],'completo');self.assertEqual(s['songs'][0]['status'],'pending')
        self.assertEqual(self.req('POST','/api/song-status',{'id':s['songs'][0]['id'],'status':'approved'})[0],200)
        self.assertEqual(self.req('POST','/api/demo-plan',{'plan':'free'})[0],200)
        self.assertEqual(self.req('POST',p+'/song',{'title':'Outra','artist':''},False)[0],403)
        self.assertEqual(len(self.req('GET','/api/state')[1]['plus']['songs']),1)
    def test_message_moderation_and_gift_reservation(self):
        _,p=self.confirmed(); _,q=self.confirmed('Outro')
        s,m,_=self.req('POST',p+'/message',{'text':'Feliz aniversario!'},False);self.assertEqual(s,201)
        self.assertEqual(self.req('GET',q+'/experience',auth=False)[1]['messages'],[])
        self.assertEqual(self.req('POST','/api/message-status',{'id':m['id'],'status':'approved'})[0],200)
        self.assertEqual(self.req('GET',q+'/experience',auth=False)[1]['messages'][0]['text'],'Feliz aniversario!')
        s,g,_=self.req('POST','/api/gifts',{'name':'Livro'});self.assertEqual(s,201)
        self.assertEqual(self.req('POST',p+'/reserve',{'id':g['id'],'reserve':True},False)[0],200)
        self.assertEqual(self.req('POST',q+'/reserve',{'id':g['id'],'reserve':True},False)[0],409)
        self.assertEqual(self.req('POST',q+'/reserve',{'id':g['id'],'reserve':False},False)[0],403)
        self.assertNotIn('reserved_by',self.req('GET',q+'/experience',auth=False)[1]['gifts'][0])
        self.assertEqual(self.req('POST',p+'/reserve',{'id':g['id'],'reserve':False},False)[0],200)
        self.assertEqual(self.req('POST',q+'/reserve',{'id':g['id'],'reserve':True},False)[0],200)
    def test_album_zip_only_approved_admin(self):
        _,p=self.confirmed(); png='iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aSyoAAAAASUVORK5CYII='
        ids=[]
        for _ in range(2):
            s,m,_=self.req('POST',p+'/media',{'data':'data:image/png;base64,'+png},False);self.assertEqual(s,201);ids.append(m['id'])
        self.req('POST','/api/moderate',{'id':ids[0],'status':'approved'})
        self.assertEqual(self.req('GET','/api/album.zip',auth=False)[0],401)
        s,raw,_=self.req('GET','/api/album.zip');self.assertEqual(s,200)
        with zipfile.ZipFile(io.BytesIO(raw)) as z:self.assertEqual(z.namelist(),[ids[0]+'.png'])
    def test_mission_requires_own_approved_photo(self):
        _,p=self.confirmed(); _,q=self.confirmed('Outro'); png='iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aSyoAAAAASUVORK5CYII='
        s,m,_=self.req('POST','/api/missions',{'title':'Foto do bolo'});self.assertEqual(s,201)
        s,f,_=self.req('POST',p+'/media',{'data':'data:image/png;base64,'+png,'mission_id':m['id']},False);self.assertEqual(s,201)
        self.assertEqual(self.req('GET',p+'/experience',auth=False)[1]['missions'][0]['status'],'pending')
        self.assertEqual(self.req('GET',q+'/experience',auth=False)[1]['missions'][0]['status'],'open')
        self.req('POST','/api/moderate',{'id':f['id'],'status':'approved'})
        self.assertEqual(self.req('GET',p+'/experience',auth=False)[1]['missions'][0]['status'],'completed')
    def test_vendors_private_and_persistent(self):
        _,p=self.confirmed()
        s,v,_=self.req('POST','/api/vendors',{'name':'Buffet','category':'Alimentacao','contact':'teste local','notes':'A definir'});self.assertEqual(s,201)
        self.assertEqual(self.req('GET','/api/state')[1]['plus']['vendors'][0]['name'],'Buffet')
        self.assertNotIn('vendors',self.req('GET',p+'/experience',auth=False)[1])
