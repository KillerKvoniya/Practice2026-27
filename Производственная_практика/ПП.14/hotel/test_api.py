import warnings
warnings.filterwarnings('ignore', category=DeprecationWarning)   # предупреждение Starlette про httpx
import unittest
from fastapi.testclient import TestClient
from api import app, db
from datasets import DATA, api_body

# ======================================== подготовка ========================================

client = TestClient(app, raise_server_exceptions=False)   # ошибку сервера видим как ответ 500, а не как исключение

def cleanup():
    db('DELETE FROM bookings WHERE code >= 9000')

def count(code):
    return db('SELECT count(*) FROM bookings WHERE code = %s', code)[0][0]

class Base(unittest.TestCase):
    def setUp(self):
        cleanup()
    def tearDown(self):
        cleanup()

class TestPost(Base):
    pass

# ======================================== ТК-7: GET по id ========================================

class TestGet(Base):
    def setUp(self):
        cleanup()
        self.id = db("INSERT INTO bookings (code, guest_name, check_in, check_out, guests_count, fk_room) VALUES (9100, 'Иванов И. И.', '2027-03-10', '2027-03-12', 2, 1) RETURNING booking_id")[0][0]

    def test_tk7_get_existing(self):
        """ТК-7 GET: id существующей брони"""
        r = client.get(f'/bookings/{self.id}')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), {'booking_id': self.id, 'code': 9100, 'guest_name': 'Иванов И. И.', 'check_in': '2027-03-10', 'check_out': '2027-03-12', 'guests_count': 2, 'room_id': 1})

    def test_tk7_get_999(self):
        """ТК-7 GET: id 999 (нет такой брони)"""
        self.assertEqual(client.get('/bookings/999').status_code, 404)

    def test_tk7_get_0(self):
        """ТК-7 GET: id 0"""
        self.assertEqual(client.get('/bookings/0').status_code, 404)

    def test_tk7_get_minus1(self):
        """ТК-7 GET: id -1"""
        self.assertEqual(client.get('/bookings/-1').status_code, 404)

    def test_tk7_get_abc(self):
        """ТК-7 GET: id abc"""
        self.assertEqual(client.get('/bookings/abc').status_code, 422)

# ======================================== генерация тестов POST ========================================

def make_valid(n):
    def test(self):
        body = api_body(DATA[n])
        r = client.post('/bookings', json=body)
        self.assertEqual(r.status_code, 201, r.text)
        new_id = r.json()['booking_id']
        self.assertIsInstance(new_id, int)
        g = client.get(f'/bookings/{new_id}')
        self.assertEqual(g.status_code, 200)
        self.assertEqual({k: g.json()[k] for k in body}, body)
    return test

def make_invalid(n):
    def test(self):
        d = DATA[n]
        r = client.post('/bookings', json=api_body(d))
        self.assertEqual(r.status_code, 422, r.text)
        self.assertEqual(count(int(d['code'])), 0, 'запись не должна быть создана')
    return test

for n in (1, 2, 3, 14, 15, 17, 19):
    test = make_valid(n)
    test.__doc__ = f"ТК-8 POST, корректная бронь: набор {n} ({DATA[n]['what']})"
    setattr(TestPost, f'test_tk8_set{n:02d}', test)

for n in (4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 16, 18, 20):
    test = make_invalid(n)
    test.__doc__ = f"ТК-9 POST, недопустимые данные: набор {n} ({DATA[n]['what']})"
    setattr(TestPost, f'test_tk9_set{n:02d}', test)

# ======================================== ТК-10: дубль и несуществующий номер ========================================

class TestPostErrors(Base):
    def test_tk10_duplicate_code(self):
        """ТК-10 POST: повторный номер брони"""
        body = api_body(DATA[1])
        self.assertEqual(client.post('/bookings', json=body).status_code, 201)
        r = client.post('/bookings', json=body)
        self.assertEqual(r.status_code, 409, r.text)
        self.assertEqual(count(body['code']), 1)

    def test_tk10_unknown_room(self):
        """ТК-10 POST: несуществующий номер (room_id 999)"""
        body = api_body(DATA[1])
        body['room_id'] = 999
        r = client.post('/bookings', json=body)
        self.assertEqual(r.status_code, 404, r.text)
        self.assertEqual(count(body['code']), 0)

if __name__ == '__main__':
    unittest.main(verbosity=2)
