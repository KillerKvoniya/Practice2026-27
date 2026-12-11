import unittest
import psycopg
from api import db
from datasets import DATA, to_date

# ======================================== ТК-6: ограничения БД ========================================

def cleanup():
    db('DELETE FROM bookings WHERE code >= 9000')

class TestDb(unittest.TestCase):
    def setUp(self):
        cleanup()
    def tearDown(self):
        cleanup()

CONSTRAINT = {4: 'bookings_dates_check', 5: 'bookings_dates_check', 6: 'bookings_guests_count_check', 7: 'bookings_guests_count_check'}

def make(n):
    def test(self):
        d = DATA[n]
        with self.assertRaises(psycopg.errors.CheckViolation) as cm:
            db('INSERT INTO bookings (code, guest_name, check_in, check_out, guests_count, fk_room) VALUES (%s, %s, %s, %s, %s, %s)',
               int(d['code']), d['name'], to_date(d['d1']), to_date(d['d2']), int(d['people']), 1)
        self.assertEqual(cm.exception.diag.constraint_name, CONSTRAINT[n])
        self.assertEqual(db('SELECT count(*) FROM bookings WHERE code = %s', int(d['code'])), [(0,)])
    return test

for n in CONSTRAINT:
    test = make(n)
    test.__doc__ = f"ТК-6 БД, прямой INSERT: набор {n} ({DATA[n]['what']})"
    setattr(TestDb, f'test_tk6_set{n:02d}', test)

if __name__ == '__main__':
    unittest.main(verbosity=2)
