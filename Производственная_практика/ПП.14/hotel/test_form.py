import os
os.environ['QT_QPA_PLATFORM'] = 'offscreen'   # окно не показываем
import unittest
from PySide6.QtTest import QTest
from PySide6.QtCore import Qt
import main
from datasets import DATA, to_date

# ======================================== подготовка ========================================

def setUpModule():
    main.load_rooms()
    main.load_table()

def cleanup():
    main.db('DELETE FROM bookings WHERE code >= 9000')

def fill(d):
    main.clear_form()
    main.code.setText(d['code'])
    main.guest.setText(d['name'])
    main.room.setCurrentIndex(0)
    main.check_in.setText(d['d1'])
    main.check_out.setText(d['d2'])
    main.people.setText(d['people'])

def click_add():
    QTest.mouseClick(main.button_add, Qt.MouseButton.LeftButton)

def row(code):
    return main.db('SELECT guest_name, check_in, check_out, guests_count, fk_room FROM bookings WHERE code = %s', int(code))

class TestForm(unittest.TestCase):
    def setUp(self):
        cleanup()
    def tearDown(self):
        cleanup()
        main.load_table()

# ======================================== генерация тестов ========================================

TK = {1: [1, 2, 3, 14, 15], 2: [4, 5], 3: [6, 7, 8, 9, 10, 11], 4: [12, 13, 16], 5: [17, 18, 19, 20]}
TK_NAME = {1: 'корректные брони', 2: 'порядок дат', 3: 'число гостей', 4: 'формат и существование дат', 5: 'границы имени и номера брони'}

def make_valid(tk, n):
    def test(self):
        d = DATA[n]
        fill(d)
        click_add()
        self.assertEqual(main.message.text(), 'Бронь добавлена')
        self.assertEqual(row(d['code']), [(d['name'], to_date(d['d1']), to_date(d['d2']), int(d['people']), main.room.itemData(0))])
        last = main.table.rowCount() - 1
        self.assertEqual(main.table.item(last, 0).text(), d['code'], 'новой брони нет в таблице')
    return test

def make_invalid(tk, n):
    def test(self):
        d = DATA[n]
        fill(d)
        click_add()
        msg = main.message.text()
        if d['error'] == '*':
            self.assertTrue(msg and msg != 'Бронь добавлена', 'ожидалось сообщение об ошибке, получено: ' + repr(msg))
        else:
            self.assertEqual(msg, d['error'])
        self.assertEqual(row(d['code']), [], 'запись не должна быть создана')
    return test

for tk, sets in TK.items():
    for n in sets:
        maker = make_valid if DATA[n]['error'] is None else make_invalid
        test = maker(tk, n)
        test.__doc__ = f"ТК-{tk} форма, {TK_NAME[tk]}: набор {n} ({DATA[n]['what']})"
        setattr(TestForm, f'test_tk{tk}_set{n:02d}', test)

if __name__ == '__main__':
    unittest.main(verbosity=2)
