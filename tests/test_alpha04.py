import io
import unittest
import zipfile
from PIL import Image
import test_api
from test_alpha03 import image_data


class Alpha04Tests(unittest.TestCase):
    setUp = test_api.ApiTests.setUp
    tearDown = test_api.ApiTests.tearDown
    req = test_api.ApiTests.req
    guest = test_api.ApiTests.guest

    def update_event(self, title):
        return self.req('PUT', '/api/event', {'title':title,'date':'2027-06-20','time':'19:00','venue':'Salao','message':'Bem-vindos','budget':123456,'theme':'rose'})

    def confirm(self, g, count=1):
        path='/api/invite/'+g['token']
        self.assertEqual(self.req('POST',path,{'status':'confirmed','count':count},False)[0],200)
        return path

    def approved_photo(self, path):
        status,photo,_=self.req('POST',path+'/media',{'data':image_data()},False)
        self.assertEqual(status,201)
        self.assertEqual(self.req('POST','/api/moderate',{'id':photo['id'],'status':'approved'})[0],200)
        return photo['id']

    def test_publish_snapshot_keeps_draft_private(self):
        g=self.guest(); p='/api/invite/'+g['token']
        self.update_event('Publicacao original')
        self.assertEqual(self.req('POST','/api/publish',{},False)[0],401)
        status,v,_=self.req('POST','/api/publish',{});self.assertEqual(status,201)
        self.update_event('Rascunho privado')
        self.assertEqual(self.req('GET',p,auth=False)[1]['event']['title'],'Publicacao original')
        self.assertNotIn('budget',self.req('GET',p,auth=False)[1]['event'])
        self.assertTrue(self.req('GET','/api/state')[1]['publication']['dirty'])
        self.assertIn(b'SUMMARY:Publicacao original',self.req('GET',p+'/calendar',auth=False)[1])
        status,new,_=self.req('POST','/api/publish',{});self.assertEqual(status,201)
        self.assertNotEqual(new['id'],v['id'])
        self.assertEqual(self.req('GET',p,auth=False)[1]['event']['title'],'Rascunho privado')

    def test_restore_version_is_draft_only_and_preserves_budget(self):
        g=self.guest();p='/api/invite/'+g['token']
        self.update_event('Primeira versao');status,v,_=self.req('POST','/api/publish',{});self.assertEqual(status,201)
        self.update_event('Segunda versao');self.req('POST','/api/publish',{})
        self.assertEqual(self.req('POST','/api/publish-restore',{'id':v['id']})[0],200)
        s=self.req('GET','/api/state')[1]
        self.assertEqual(s['event']['title'],'Primeira versao');self.assertEqual(s['event']['budget'],123456)
        self.assertEqual(self.req('GET',p,auth=False)[1]['event']['title'],'Segunda versao')
        self.req('POST','/api/publish',{})
        self.assertEqual(self.req('GET',p,auth=False)[1]['event']['title'],'Primeira versao')

    def test_extra_sections_and_design_are_versioned(self):
        g=self.guest();p='/api/invite/'+g['token'];
        sections={'category':'quinceanera','menu':'Jantar','travel':'Onibus','faq':'Traje formal','tributes':'Familia'}
        self.assertEqual(self.req('PUT','/api/site-sections',sections)[0],200)
        self.assertEqual(self.req('POST','/api/publish',{})[0],201)
        self.assertEqual(self.req('PUT','/api/site-sections',{**sections,'menu':'Rascunho'} )[0],200)
        self.assertEqual(self.req('GET',p+'/experience',auth=False)[1]['sections']['menu'],'Jantar')
        self.assertEqual(self.req('PUT','/api/site-sections',{**sections,'category':'unknown'})[0],400)
        self.assertEqual(self.req('PUT','/api/site-sections',sections,False)[0],401)

    def test_revoke_guest_link_and_ticket_preserves_confirmation(self):
        g=self.guest();p=self.confirm(g,2);old=self.req('GET',p+'/ticket',auth=False)[1]['code']
        self.assertEqual(self.req('POST','/api/invite-rotate',{'id':g['id']},False)[0],401)
        status,r,_=self.req('POST','/api/invite-rotate',{'id':g['id']});self.assertEqual(status,200)
        self.assertEqual(self.req('GET',p,auth=False)[0],404)
        new='/api/invite/'+r['token'];self.assertEqual(self.req('GET',new,auth=False)[1]['guest']['count'],2)
        self.assertEqual(self.req('POST','/api/qr-checkin',{'code':old})[0],404)
        new_code=self.req('GET',new+'/ticket',auth=False)[1]['code']
        self.assertNotEqual(old,new_code)
        self.assertEqual(self.req('POST','/api/qr-checkin',{'code':new_code})[0],200)

    def test_gallery_reactions_are_idempotent_and_authorized(self):
        g=self.guest();p=self.confirm(g);other=self.guest('Outra familia');q='/api/invite/'+other['token'];mid=self.approved_photo(p)
        self.assertEqual(self.req('POST',q+'/reaction',{'id':mid,'liked':True},False)[0],403)
        for _ in range(2):self.assertEqual(self.req('POST',p+'/reaction',{'id':mid,'liked':True},False)[0],200)
        m=self.req('GET',p+'/gallery',auth=False)[1][0];self.assertEqual(m['likes'],1);self.assertTrue(m['liked'])
        self.assertFalse(self.req('GET',q+'/gallery',auth=False)[1][0]['liked'])
        self.assertEqual(self.req('POST',p+'/reaction',{'id':mid,'liked':False},False)[0],200)
        self.assertEqual(self.req('GET',p+'/gallery',auth=False)[1][0]['likes'],0)
        self.req('POST','/api/moderate',{'id':mid,'status':'rejected'})
        self.assertEqual(self.req('POST',p+'/reaction',{'id':mid,'liked':True},False)[0],404)

    def test_media_reports_private_and_resolvable(self):
        g=self.guest();p=self.confirm(g);mid=self.approved_photo(p)
        self.assertEqual(self.req('POST',p+'/report',{'id':mid,'reason':'privacy'},False)[0],201)
        self.assertEqual(self.req('POST',p+'/report',{'id':mid,'reason':'privacy'},False)[0],409)
        reports=self.req('GET','/api/state')[1]['media_reports'];self.assertEqual(len(reports),1)
        self.assertNotIn('reports',self.req('GET',p+'/gallery',auth=False)[1][0])
        self.assertEqual(self.req('POST','/api/report-resolve',{'id':reports[0]['id'],'hide':True},False)[0],401)
        self.assertEqual(self.req('POST','/api/report-resolve',{'id':reports[0]['id'],'hide':True})[0],200)
        self.assertEqual(self.req('GET',p+'/gallery',auth=False)[1],[])
        self.assertEqual(self.req('GET','/api/state')[1]['media_reports'][0]['status'],'resolved')

    def test_pending_guest_can_report_approved_photo(self):
        p=self.confirm(self.guest());mid=self.approved_photo(p)
        q='/api/invite/'+self.guest('Pendente')['token']
        self.assertEqual(self.req('POST',q+'/report',{'id':mid,'reason':'privacy'},False)[0],201)

    def test_event_report_only_aggregate_and_admin(self):
        g=self.guest('Pessoa privada');self.confirm(g,2)
        self.req('POST','/api/expenses',{'name':'Buffet','cents':10000,'paid':True})
        self.assertEqual(self.req('GET','/api/event-report',auth=False)[0],401)
        s,report,_=self.req('GET','/api/event-report');self.assertEqual(s,200)
        self.assertEqual(report['guests']['confirmed_people'],2)
        self.assertEqual(report['budget']['paid_cents'],10000)
        self.assertNotIn(g['token'],str(report));self.assertNotIn(g['name'],str(report))

    def test_memories_zip_only_approved_sanitized_assets(self):
        g=self.guest();p=self.confirm(g);mid=self.approved_photo(p)
        self.req('POST',p+'/media',{'data':image_data()},False)
        _,m,_=self.req('POST',p+'/message',{'text':'<script>texto</script>'},False)
        self.req('POST','/api/message-status',{'id':m['id'],'status':'approved'})
        self.req('POST',p+'/message',{'text':'Recado privado pendente'},False)
        self.assertEqual(self.req('GET','/api/memories.zip',auth=False)[0],401)
        s,raw,_=self.req('GET','/api/memories.zip');self.assertEqual(s,200)
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            self.assertEqual(set(z.namelist()),{'index.html','media/'+mid+'.jpg'})
            html=z.read('index.html').decode();self.assertIn('&lt;script&gt;texto&lt;/script&gt;',html)
            self.assertNotIn('<script>',html);self.assertNotIn(g['token'],html);self.assertNotIn('Recado privado pendente',html)
            self.assertEqual(len(Image.open(io.BytesIO(z.read('media/'+mid+'.jpg'))).getexif()),0)
