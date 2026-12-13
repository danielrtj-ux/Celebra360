import csv
import io
import unittest
from concurrent.futures import ThreadPoolExecutor
import test_api


class Alpha06Tests(unittest.TestCase):
    setUp = test_api.ApiTests.setUp
    tearDown = test_api.ApiTests.tearDown
    req = test_api.ApiTests.req
    guest = test_api.ApiTests.guest

    def expense(self, name='Buffet', cents=10000, paid=False):
        s, e, _ = self.req('POST', '/api/expenses', {'name': name, 'cents': cents, 'paid': paid})
        self.assertEqual(s, 201)
        return e

    def details(self, e, **extra):
        return self.req('PUT', '/api/expense-details', {'id': e['id'], 'category': 'Buffet', 'planned_cents': 12000, **extra})

    def schedule(self, e):
        return self.details(e, installments=[{'cents': 4000, 'due': '2020-01-01'}, {'cents': 6000, 'due': '2099-12-31'}])

    def planning(self):
        s, p, _ = self.req('GET', '/api/planning')
        self.assertEqual(s, 200)
        return p

    def test_planning_preserves_legacy_expenses_and_paid_totals(self):
        self.expense('A', 1234, True)
        self.expense('B', 765, False)
        p = self.planning()
        self.assertEqual(p['totals']['committed_cents'], 1999)
        self.assertEqual(p['totals']['paid_cents'], 1234)
        self.assertEqual(p['totals']['outstanding_cents'], 765)
        self.assertEqual(p['totals']['unallocated_due_cents'], 765)

    def test_installment_schedule_reconciles_partial_payments(self):
        e = self.expense()
        s, _, _ = self.schedule(e); self.assertEqual(s, 200)
        p = self.planning()
        self.assertEqual(p['totals']['overdue_cents'], 4000)
        self.assertEqual(p['totals']['planned_categories_cents'], 12000)
        a, b = p['expenses'][0]['installments']
        self.assertEqual(self.req('PUT', '/api/installment', {'id': a['id'], 'paid': True})[0], 200)
        self.assertEqual(self.planning()['totals']['paid_cents'], 4000)
        self.assertEqual(self.req('GET', '/api/event-report')[1]['budget']['paid_cents'], 4000)
        self.assertFalse(self.req('GET', '/api/state')[1]['expenses'][0]['paid'])
        self.assertEqual(self.req('PUT', '/api/installment', {'id': b['id'], 'paid': True})[0], 200)
        self.assertTrue(self.req('GET', '/api/state')[1]['expenses'][0]['paid'])
        self.assertEqual(self.planning()['totals']['outstanding_cents'], 0)

    def test_schedule_rejects_bad_amounts_dates_and_replacement(self):
        e = self.expense()
        for schedule in ([{'cents': 9999, 'due': '2027-01-01'}], [{'cents': 10000, 'due': '2027-02-30'}], [{'cents': True, 'due': '2027-01-01'}], []):
            self.assertEqual(self.details(e, installments=schedule)[0], 400)
        self.assertEqual(self.planning()['expenses'][0]['installments'], [])
        self.assertEqual(self.schedule(e)[0], 200)
        self.assertEqual(self.details(e, installments=[{'cents': 10000, 'due': '2027-01-01'}])[0], 409)
        self.assertEqual(len(self.planning()['expenses'][0]['installments']), 2)
        paid = self.expense('Ja pago', 10000, True)
        self.assertEqual(self.schedule(paid)[0], 409)

    def test_concurrent_installment_updates_are_idempotent(self):
        e = self.expense(); self.assertEqual(self.schedule(e)[0], 200)
        a = self.planning()['expenses'][0]['installments'][0]
        with ThreadPoolExecutor(max_workers=2) as pool:
            codes = list(pool.map(lambda _: self.req('PUT', '/api/installment', {'id': a['id'], 'paid': True})[0], range(2)))
        self.assertEqual(codes, [200, 200])
        self.assertEqual(self.planning()['totals']['paid_cents'], 4000)
        self.assertEqual(self.req('PUT', '/api/installment', {'id': a['id'], 'paid': False})[0], 200)
        self.assertEqual(self.planning()['totals']['paid_cents'], 0)

    def test_task_deadline_owner_priority_and_legacy_completion(self):
        t = self.req('POST', '/api/tasks', {'name': 'Contratar DJ'})[1]
        d = {'id': t['id'], 'due': '2020-01-01', 'owner': 'Organizador', 'priority': 'high'}
        self.assertEqual(self.req('PUT', '/api/task-details', {**d, 'due': '2027-02-30'})[0], 400)
        self.assertEqual(self.req('PUT', '/api/task-details', d)[0], 200)
        task = next(t2 for t2 in self.planning()['tasks'] if t2['id'] == t['id'])
        self.assertEqual((task['owner'], task['priority'], task['overdue']), ('Organizador', 'high', True))
        self.assertEqual(self.req('PUT', '/api/task', {'id': t['id'], 'done': True})[0], 200)
        task = next(t2 for t2 in self.planning()['tasks'] if t2['id'] == t['id'])
        self.assertFalse(task['overdue'])

    def test_checklist_template_can_be_applied_without_duplication(self):
        s, first, _ = self.req('POST', '/api/checklist-template', {'kind': 'quinceanera'})
        self.assertEqual(s, 200); self.assertGreater(first['created'], 0)
        before = len(self.planning()['tasks'])
        self.assertEqual(self.req('POST', '/api/checklist-template', {'kind': 'quinceanera'})[1]['created'], 0)
        self.assertEqual(len(self.planning()['tasks']), before)
        self.assertEqual(self.req('POST', '/api/checklist-template', {'kind': 'invalid'})[0], 400)

    def test_financial_export_is_private_and_safe_for_spreadsheets(self):
        e = self.expense('=1+1')
        self.assertEqual(self.schedule(e)[0], 200)
        self.assertEqual(self.req('GET', '/api/planning.csv', auth=False)[0], 401)
        self.assertEqual(self.req('GET', '/api/planning', auth=False)[0], 401)
        self.assertEqual(self.req('PUT', '/api/expense-details', {'id': e['id']}, auth=False)[0], 401)
        self.assertNotIn('planning', self.req('GET', '/api/invite/' + self.guest()['token'], auth=False)[1])
        s, raw, h = self.req('GET', '/api/planning.csv'); self.assertEqual(s, 200)
        self.assertIn('attachment', h['Content-Disposition'])
        r = list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
        self.assertEqual(len(r), 2)
        self.assertEqual(r[0]['despesa'], "'=1+1")
        self.assertEqual(sum(int(x['parcela_centavos']) for x in r), 10000)

    def test_legacy_payment_can_be_updated_but_not_bypass_installments(self):
        e = self.expense('Avulsa', 1234)
        self.assertEqual(self.req('PUT', '/api/expense-payment', {'id': e['id'], 'paid': True})[0], 200)
        self.assertEqual(self.planning()['totals']['paid_cents'], 1234)
        self.assertEqual(self.req('PUT', '/api/expense-payment', {'id': e['id'], 'paid': False})[0], 200)
        scheduled = self.expense('Parcelada')
        self.assertEqual(self.schedule(scheduled)[0], 200)
        self.assertEqual(self.req('PUT', '/api/expense-payment', {'id': scheduled['id'], 'paid': True})[0], 409)
        self.assertEqual(self.planning()['totals']['paid_cents'], 0)

    def test_vendor_and_category_report_are_validated(self):
        e = self.expense()
        self.assertEqual(self.details(e, vendor_id='missing')[0], 404)
        v = self.req('POST', '/api/vendors', {'name': 'Fornecedor', 'category': 'Buffet', 'contact': '', 'notes': ''})[1]
        self.assertEqual(self.details(e, vendor_id=v['id'])[0], 200)
        p = self.planning()
        self.assertEqual(p['expenses'][0]['vendor_id'], v['id'])
        self.assertEqual(p['categories'], [{'category': 'Buffet', 'planned_cents': 12000, 'committed_cents': 10000, 'paid_cents': 0}])
