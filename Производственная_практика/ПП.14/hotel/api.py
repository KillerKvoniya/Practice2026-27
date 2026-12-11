from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from datetime import date
import psycopg

# ======================================== подключение ========================================

def db(query, *args):
    with psycopg.connect(
        dbname = 'hotel',
        user = 'postgres',
        password = '12345',
        host = 'localhost',
        port = '5432'
    ) as conn:
        with conn.cursor() as cur:
            cur.execute(query, args)
            if not cur.description:
                return []
            else:
                return cur.fetchall()

# ======================================== приложение ========================================

app = FastAPI()

# ======================================== GET: бронь по id ========================================

@app.get('/bookings/{booking_id}')
def get_booking(booking_id: int):
    try:
        rows = db('SELECT booking_id, code, guest_name, check_in, check_out, guests_count, fk_room FROM bookings WHERE booking_id = %s', booking_id)
    except psycopg.OperationalError:
        raise HTTPException(status_code=503, detail='Не удалось подключиться к базе данных')

    if not rows:
        raise HTTPException(status_code=404, detail='Бронь не найдена')

    b = rows[0]
    return {'booking_id': b[0], 'code': b[1], 'guest_name': b[2], 'check_in': b[3], 'check_out': b[4], 'guests_count': b[5], 'room_id': b[6]}

# ======================================== модель брони ========================================

class Booking(BaseModel):
    code: int
    guest_name: str
    check_in: date
    check_out: date
    guests_count: int
    room_id: int

# ======================================== POST: добавить бронь ========================================

@app.post('/bookings', status_code=201)
def add_booking(b: Booking):
    if not b.guest_name.strip():
        raise HTTPException(status_code=422, detail='Заполните поле: guest_name')

    if b.check_out <= b.check_in:
        raise HTTPException(status_code=422, detail='Дата выезда должна быть позже даты заезда')

    if b.guests_count < 1 or b.guests_count > 4:
        raise HTTPException(status_code=422, detail='Гостей должно быть от 1 до 4')

    if len(b.guest_name.strip()) > 255:
        raise HTTPException(status_code=422, detail='Имя гостя — не более 255 символов')

    if b.code < -2147483648 or b.code > 2147483647:
        raise HTTPException(status_code=422, detail='Номер брони вне допустимого диапазона')

    try:
        rows = db('INSERT INTO bookings (code, guest_name, check_in, check_out, guests_count, fk_room) VALUES (%s, %s, %s, %s, %s, %s) RETURNING booking_id', b.code, b.guest_name.strip(), b.check_in, b.check_out, b.guests_count, b.room_id)
    except psycopg.errors.UniqueViolation:
        raise HTTPException(status_code=409, detail='Бронь с таким номером уже существует')
    except psycopg.errors.ForeignKeyViolation:
        raise HTTPException(status_code=404, detail='Номер с таким id не существует')
    except psycopg.errors.CheckViolation:
        raise HTTPException(status_code=422, detail='Недопустимые даты или число гостей')
    except psycopg.OperationalError:
        raise HTTPException(status_code=503, detail='Не удалось подключиться к базе данных')

    return {'booking_id': rows[0][0]}