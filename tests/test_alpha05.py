import unittest
from concurrent.futures import ThreadPoolExecutor
import test_api


class Alpha05Tests(unittest.TestCase):
    setUp=test_api.ApiTests.setUp
    tearDown=test_api.ApiTests.tearDown
    req=test_api.ApiTests.req
    guest=test_api.ApiTests.guest

    def named_group(self):
        g=self.guest('Familia Silva');p='/api/invite/'+g['token']
        s,_,_=self.req('POST',p,{'status':'confirmed','count':2,'members':['Maria Silva','Joao Silva']},False)
        self.assertEqual(s,200)
        return g,p

    def test_named_members_validation_and_privacy(self):
        g=self.guest('Familia');p='/api/invite/'+g['token']
        q='/api/invite/'+self.guest('Outra familia')['token']
        for names in (['Maria'],['Maria',''],['Maria','Joao','Ana'],'Maria'):
            self.assertEqual(self.req('POST',p,{'status':'confirmed','count':2,'members':names},False)[0],400)
        self.assertEqual(self.req('POST',p,{'status':'confirmed','count':2,'members':['Maria','Joao']},False)[0],200)
        gstate=self.req('GET',p,auth=False)[1]['guest']
        self.assertEqual([m['name'] for m in gstate['members']],['Maria','Joao'])
        self.assertNotIn('code',gstate['members'][0]);self.assertEqual(self.req('GET',q,auth=False)[1]['guest']['members'],[])

    def test_personal_ticket_and_partial_checkin(self):
        g,p=self.named_group();s,t,_=self.req('GET',p+'/ticket',auth=False);self.assertEqual(s,200)
        self.assertEqual(t['kind'],'individual');self.assertNotIn('code',t)
        a,b=t['members'];self.assertNotEqual(a['code'],b['code'])
        self.assertTrue(a['qr'].startswith('data:image/png;base64,'))
        self.assertEqual(self.req('POST','/api/checkin',{'id':g['id']})[0],409)
        self.assertEqual(self.req('POST','/api/qr-checkin',{'code':a['code']},False)[0],401)
        self.assertEqual(self.req('POST','/api/qr-checkin',{'code':a['code']})[0],200)
        gs=self.req('GET',p,auth=False)[1]['guest'];self.assertEqual(gs['checked_count'],1);self.assertIsNone(gs['checked_at'])
        self.assertEqual(self.req('GET','/api/event-report')[1]['guests']['checked_in_people'],1)
        self.assertEqual(self.req('POST','/api/qr-checkin',{'code':a['code']})[0],409)
        self.assertEqual(self.req('POST',p,{'status':'declined','count':0},False)[0],409)
        self.assertEqual(self.req('POST','/api/member-checkin',{'id':b['id']})[0],200)
        gs=self.req('GET',p,auth=False)[1]['guest'];self.assertEqual(gs['checked_count'],2);self.assertTrue(gs['checked_at'])
        self.assertEqual(self.req('GET','/api/event-report')[1]['guests']['checked_in_people'],2)

    def test_named_ticket_rotation_and_response_changes(self):
        g,p=self.named_group();t=self.req('GET',p+'/ticket',auth=False)[1];self.assertEqual(t.get('kind'),'individual');old=t['members'][0]['code']
        self.assertEqual(self.req('POST',p,{'status':'confirmed','count':1,'members':['Maria Silva']},False)[0],200)
        self.assertEqual(self.req('POST','/api/qr-checkin',{'code':old})[0],404)
        t=self.req('GET',p+'/ticket',auth=False)[1];self.assertEqual(len(t['members']),1);old=t['members'][0]['code']
        status,r,_=self.req('POST','/api/invite-rotate',{'id':g['id']});self.assertEqual(status,200)
        self.assertEqual(self.req('GET',p,auth=False)[0],404)
        self.assertEqual(self.req('POST','/api/qr-checkin',{'code':old})[0],404)
        self.assertEqual(len(self.req('GET','/api/invite/'+r['token']+'/ticket',auth=False)[1]['members']),1)

    def test_named_group_old_ticket_cannot_bypass_partial_attendance(self):
        g=self.guest();p='/api/invite/'+g['token']
        self.req('POST',p,{'status':'confirmed','count':2},False);legacy=self.req('GET',p+'/ticket',auth=False)[1]['code']
        self.assertEqual(self.req('POST',p,{'status':'confirmed','count':2,'members':['Pessoa A','Pessoa B']},False)[0],200)
        self.assertEqual(self.req('POST','/api/qr-checkin',{'code':legacy})[0],409)
        self.assertEqual(self.req('GET','/api/event-report')[1]['guests']['checked_in_people'],0)

    def test_concurrent_individual_ticket_is_counted_once(self):
        _,p=self.named_group();t=self.req('GET',p+'/ticket',auth=False)[1];self.assertEqual(t.get('kind'),'individual');code=t['members'][0]['code']
        with ThreadPoolExecutor(max_workers=2) as pool:
            results=list(pool.map(lambda _:self.req('POST','/api/qr-checkin',{'code':code})[0],range(2)))
        self.assertEqual(sorted(results),[200,409]);self.assertEqual(self.req('GET','/api/event-report')[1]['guests']['checked_in_people'],1)
