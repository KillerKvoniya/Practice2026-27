from datetime import datetime

# ======================================== ожидаемые сообщения формы ========================================

E_DATES = 'Дата выезда должна быть позже даты заезда'
E_GUESTS = 'Гостей должно быть от 1 до 4'
E_INT = 'Номер брони и число гостей — целые числа'
E_EMPTY = 'Заполните поле: Гостей'
E_FORMAT = 'Дата — в формате ДД.ММ.ГГГГ'
E_ANY = '*'   # подойдёт любое сообщение об ошибке

# ======================================== наборы данных ========================================

DATA = {}

def add(n, what, d1='10.03.2027', d2='12.03.2027', people='2', name='Иванов И. И.', code=None, error=None):
    DATA[n] = {
        'n': n, 'what': what, 'd1': d1, 'd2': d2, 'people': people, 'name': name,
        'code': str(code) if code is not None else str(9000 + n),
        'error': error,   # None — бронь должна быть принята
    }

add(1,  'норма')
add(2,  'минимум: 1 ночь, 1 гость', d2='11.03.2027', people='1')
add(3,  'максимум гостей', people='4')
add(4,  'равные даты', d2='10.03.2027', error=E_DATES)
add(5,  'выезд раньше заезда', d1='12.03.2027', d2='10.03.2027', error=E_DATES)
add(6,  'гостей 0', people='0', error=E_GUESTS)
add(7,  'гостей 5', people='5', error=E_GUESTS)
add(8,  'гостей -1', people='-1', error=E_GUESTS)
add(9,  'гостей abc', people='abc', error=E_INT)
add(10, 'гостей 2.5', people='2.5', error=E_INT)
add(11, 'гостей не заполнено', people='', error=E_EMPTY)
add(12, 'дата 31.02.2027', d1='31.02.2027', d2='02.03.2027', error=E_FORMAT)
add(13, 'дата текстом', d1='abc', error=E_FORMAT)
add(14, 'переход через год', d1='31.12.2026', d2='01.01.2027')
add(15, '29 февраля, високосный год', d1='29.02.2028', d2='01.03.2028')
add(16, '29 февраля, невисокосный год', d1='29.02.2027', d2='02.03.2027', error=E_FORMAT)
add(17, 'имя 255 символов', name='а' * 255)
add(18, 'имя 256 символов', name='а' * 256, error=E_ANY)
add(19, 'номер брони 2147483647', code=2147483647)
add(20, 'номер брони 2147483648', code=2147483648, error=E_ANY)

# ======================================== помощники ========================================

def to_date(text):
    return datetime.strptime(text, '%d.%m.%Y').date()

def api_body(d):
    # даты для API: ДД.ММ.ГГГГ -> ГГГГ-ММ-ДД (несуществующие и текст остаются недопустимыми)
    def iso(s):
        p = s.split('.')
        return f'{p[2]}-{p[1]}-{p[0]}' if len(p) == 3 else s

    body = {'code': int(d['code']), 'guest_name': d['name'], 'check_in': iso(d['d1']), 'check_out': iso(d['d2']), 'room_id': 1}
    p = d['people']
    if p != '':
        try:
            body['guests_count'] = int(p)
        except ValueError:
            try:
                body['guests_count'] = float(p)
            except ValueError:
                body['guests_count'] = p
    return body
