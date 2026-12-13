import base64
import io
import unittest
from PIL import Image
import test_api


def image_data():
    out=io.BytesIO()
    Image.new('RGB',(8,8),(128,40,70)).save(out,'JPEG')
    return 'data:image/jpeg;base64,'+base64.b64encode(out.getvalue()).decode()


class Alpha03Tests(unittest.TestCase):
    setUp=test_api.ApiTests.setUp
    tearDown=test_api.ApiTests.tearDown
    req=test_api.ApiTests.req
    guest=test_api.ApiTests.guest

    def test_bulk_import_atomic_and_idempotent(self):
        path='/api/guest-import'
        data={'rows':[{'name':'Familia A','group':'Familia','limit':3},{'name':'Pessoa B','group':'Amigos','limit':1}]}
        self.assertEqual(self.req('POST',path,data,False)[0],401)
        invalid={'rows':[data['rows'][0],{'name':'Pessoa C','group':'','limit':0}]}
        self.assertEqual(self.req('POST',path,invalid)[0],400)
        self.assertEqual(self.req('GET','/api/state')[1]['guests'],[])
        self.assertEqual(self.req('POST',path,data)[1]['created'],2)
        self.assertEqual(self.req('POST',path,data)[1]['created'],0)
        self.assertEqual(len(self.req('GET','/api/state')[1]['guests']),2)

    def test_questions_required_and_answers_private(self):
        g=self.guest(); p='/api/invite/'+g['token']
        other=self.guest('Outra familia'); q='/api/invite/'+other['token']
        s,question,_=self.req('POST','/api/rsvp-questions',{'prompt':'Qual prato?','required':True})
        self.assertEqual(s,201); id=question['id']
        self.assertEqual(self.req('POST',p,{'status':'confirmed','count':1},False)[0],400)
        self.assertEqual(self.req('POST',p,{'status':'confirmed','count':1,'answers':{id:'Vegetariano'}},False)[0],200)
        mine=self.req('GET',p,auth=False)[1]['rsvp']; theirs=self.req('GET',q,auth=False)[1]['rsvp']
        self.assertEqual(mine['answers'][id],'Vegetariano');self.assertEqual(theirs['answers'],{})
        self.assertEqual(self.req('GET','/api/state')[1]['rsvp']['answers'][g['id']][id],'Vegetariano')
        self.assertEqual(self.req('POST',p,{'status':'declined','count':0},False)[0],200)
        self.assertEqual(self.req('GET',p,auth=False)[1]['rsvp']['answers'],{})

    def test_rsvp_deadline_and_reopen(self):
        g=self.guest(); p='/api/invite/'+g['token']
        self.assertEqual(self.req('PUT','/api/rsvp-settings',{'deadline':'2000-01-01','open':True})[0],200)
        self.assertFalse(self.req('GET',p,auth=False)[1]['rsvp']['accepting'])
        self.assertEqual(self.req('POST',p,{'status':'confirmed','count':1},False)[0],409)
        self.assertEqual(self.req('PUT','/api/rsvp-settings',{'deadline':'','open':True})[0],200)
        self.assertEqual(self.req('POST',p,{'status':'confirmed','count':1},False)[0],200)

    def test_album_qr_is_upload_only_and_rotatable(self):
        self.assertEqual(self.req('GET','/api/album-link',auth=False)[0],401)
        s,link,_=self.req('GET','/api/album-link');self.assertEqual(s,200)
        self.assertTrue(base64.b64decode(link['qr'].split(',')[1]).startswith(b'\x89PNG'))
        p='/api/album-access/'+link['token']
        self.assertEqual(self.req('GET',p,auth=False)[0],200)
        self.assertEqual(self.req('GET',p+'/gallery',auth=False)[0],401)
        self.assertEqual(self.req('POST',p,{'data':image_data()},False)[0],201)
        self.assertEqual(self.req('GET','/api/state')[1]['media'][0]['status'],'pending')
        self.assertEqual(self.req('POST','/api/album-rotate',{})[0],200)
        self.assertEqual(self.req('GET',p,auth=False)[0],404)
        self.assertNotEqual(self.req('GET','/api/album-link')[1]['token'],link['token'])

    def test_pause_all_uploads_preserves_approved_content(self):
        g=self.guest(); p='/api/invite/'+g['token'];s,link,_=self.req('GET','/api/album-link');self.assertEqual(s,200); a='/api/album-access/'+link['token']
        s,m,_=self.req('POST',a,{'data':image_data()},False);self.assertEqual(s,201)
        self.req('POST','/api/moderate',{'id':m['id'],'status':'approved'})
        self.assertEqual(self.req('PUT','/api/album-settings',{'open':False})[0],200)
        self.assertEqual(self.req('POST',a,{'data':image_data()},False)[0],409)
        self.assertEqual(self.req('POST',p+'/media',{'data':image_data()},False)[0],409)
        self.assertEqual(len(self.req('GET',p+'/gallery',auth=False)[1]),1)

    def test_calendar_download_is_private_and_escaped(self):
        g=self.guest(); p='/api/invite/'+g['token']
        self.req('PUT','/api/event',{'title':'Festa; de 15 anos','date':'2027-06-20','time':'19:00','venue':'Salao, Sinop','message':'Bem-vindos','budget':10000,'theme':'rose'})
        s,raw,h=self.req('GET',p+'/calendar',auth=False);self.assertEqual(s,200)
        self.assertTrue(h['Content-Type'].startswith('text/calendar'))
        self.assertIn(b'DTSTART:20270620T230000Z',raw)
        self.assertIn(b'SUMMARY:Festa\\; de 15 anos',raw)
        self.assertIn(b'LOCATION:Salao\\, Sinop',raw)
        self.assertNotIn(g['token'].encode(),raw)

    def test_gallery_derivative_strips_exif_preserves_original(self):
        g=self.guest(); p='/api/invite/'+g['token']; out=io.BytesIO()
        img=Image.new('RGB',(10,10),'red'); exif=img.getexif();exif[270]='private location note';img.save(out,'JPEG',exif=exif)
        raw=out.getvalue();data='data:image/jpeg;base64,'+base64.b64encode(raw).decode()
        s,m,_=self.req('POST',p+'/media',{'data':data},False);self.assertEqual(s,201)
        self.req('POST','/api/moderate',{'id':m['id'],'status':'approved'})
        s,shared,_=self.req('GET',p+'/media/'+m['id'],auth=False);self.assertEqual(s,200)
        self.assertNotIn('private location note',str(Image.open(io.BytesIO(shared)).getexif()))
        self.assertEqual(self.req('GET','/media/'+m['id'])[1],raw)

    def test_fake_jpeg_rejected(self):
        g=self.guest();p='/api/invite/'+g['token']+'/media'
        fake='data:image/jpeg;base64,'+base64.b64encode(b'\xff\xd8\xffnot a photograph\xff\xd9').decode()
        self.assertEqual(self.req('POST',p,{'data':fake},False)[0],400)
