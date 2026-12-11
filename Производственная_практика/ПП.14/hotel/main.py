from PySide6.QtWidgets import *
from PySide6.QtCore import QTimer
from datetime import datetime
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

# ======================================== флаги ========================================

row_changed = False

# ======================================== окно ========================================

app = QApplication([])

window = QWidget()
window.resize(680, 525)
window.setWindowTitle('Бронирование номеров')
table = QTableWidget(0,6)
table.setHorizontalHeaderLabels(['№', 'Гость', 'Заезд', 'Выезд', 'Гостей', 'Номер'])
table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
table.setColumnWidth(0, 55)   # Номер брони
table.setColumnWidth(1, 190)  # Гость
table.setColumnWidth(2, 100)  # Дата заезда
table.setColumnWidth(3, 100)  # Дата выезда
table.setColumnWidth(4, 60)   # Гостей
table.setColumnWidth(5, 80)   # Номер комнаты

message = QLabel()

code = QLineEdit()
code.setPlaceholderText('Введите номер брони...')

guest = QLineEdit()
guest.setPlaceholderText('Введите имя гостя...')

room = QComboBox()
room.setCurrentIndex(-1)
room.setPlaceholderText('Выберите номер...')

check_in = QLineEdit()
check_in.setPlaceholderText('Дата заезда (ДД.ММ.ГГГГ)...')

check_out = QLineEdit()
check_out.setPlaceholderText('Дата выезда (ДД.ММ.ГГГГ)...')

people = QLineEdit()
people.setPlaceholderText('Количество гостей (1–4)...')

button_add = QPushButton('Добавить')
button_edit = QPushButton('Изменить')
button_delete = QPushButton('Удалить')
button_clear = QPushButton('Очистить')

# ======================================== макет ========================================

form1 = QFormLayout()
form1.addRow('Номер брони:', code)
form1.addRow('Гость:', guest)
form1.addRow('Номер:', room)

form2 = QFormLayout()
form2.addRow('Заезд:', check_in)
form2.addRow('Выезд:', check_out)
form2.addRow('Гостей:', people)

formH = QHBoxLayout()
formH.addLayout(form1)
formH.addLayout(form2)

buttons = QHBoxLayout()
buttons.addWidget(button_add)
buttons.addWidget(button_edit)
buttons.addWidget(button_delete)
buttons.addWidget(button_clear)

layout = QVBoxLayout(window)
layout.addWidget(table)
layout.addWidget(message)
layout.addLayout(formH)
layout.addLayout(buttons)

# ======================================== заполнение таблицы ========================================

def load_table():
    try:
        bookings = db('''
                SELECT b.code, b.guest_name,
                to_char(b.check_in, 'DD.MM.YYYY'), to_char(b.check_out, 'DD.MM.YYYY'),
                b.guests_count, r.room_number
                FROM bookings b
                JOIN rooms r ON r.room_id = b.fk_room
                ORDER BY b.booking_id
            ''')
    except psycopg.OperationalError:
        message.setText('Не удалось подключиться к базе данных')
        message.setStyleSheet('color: red;')
        return

    table.setRowCount(len(bookings))

    for row, booking in enumerate(bookings):
        for col, value in enumerate(booking):
            text = '—' if value is None else str(value)
            table.setItem(row, col, QTableWidgetItem(text))

# ======================================== заполнение room ========================================

def load_rooms():
    try:
        items = db('''
                SELECT room_id, room_number 
                FROM rooms 
                ORDER BY room_number
            ''')
    except psycopg.OperationalError:
        message.setText('Не удалось подключиться к базе данных')
        message.setStyleSheet('color: red;')
        return

    for room_id, room_number in items:
        room.addItem(room_number, room_id)

    room.setCurrentIndex(-1)

# ======================================== очистка всего ========================================

def clear_form():
    code.clear()
    guest.clear()
    room.setCurrentIndex(-1)
    check_in.clear()
    check_out.clear()
    people.clear()
    table.clearSelection()
    message.clear()

# ======================================== очистка message ========================================

def message_end():
    message.clear()

# ======================================== Таймер ========================================

timer = QTimer()
timer.setSingleShot(True)
timer.timeout.connect(message_end)

# ======================================== выделение строки ========================================

def select_row ():
    global row_changed
    selected = table.selectedItems()

    if not selected:
        return
    
    r = selected[0].row()
    code.setText(table.item(r, 0).text())
    guest.setText(table.item(r, 1).text())
    check_in.setText(table.item(r, 2).text())
    check_out.setText(table.item(r, 3).text())
    people.setText(table.item(r, 4).text())
    room.setCurrentText(table.item(r, 5).text())
    row_changed = True

# ======================================== антивыделение строки ========================================

def toggle_row():
    global row_changed
    if row_changed:
        row_changed = False
    else:
        clear_form()

# ======================================== чек полей ========================================

def check_forms():

    timer.stop()

    if not code.text().strip():
        message.setText('Заполните поле: Номер брони')
        message.setStyleSheet('color: red;')
        timer.start(4000)
        return None
    
    if not guest.text().strip():
        message.setText('Заполните поле: Гость')
        message.setStyleSheet('color: red;')
        timer.start(4000)
        return None

    if room.currentIndex() == -1:
        message.setText('Заполните поле: Номер')
        message.setStyleSheet('color: red;')
        timer.start(4000)
        return None

    if not check_in.text().strip():
        message.setText('Заполните поле: Заезд')
        message.setStyleSheet('color: red;')
        timer.start(4000)
        return None

    if not check_out.text().strip():
        message.setText('Заполните поле: Выезд')
        message.setStyleSheet('color: red;')
        timer.start(4000)
        return None

    if not people.text().strip():
        message.setText('Заполните поле: Гостей')
        message.setStyleSheet('color: red;')
        timer.start(4000)
        return None

    try:
        c = int(code.text())
        p = int(people.text())
    except ValueError:
        message.setText('Номер брони и число гостей — целые числа')
        message.setStyleSheet('color: red;')
        timer.start(4000)
        return None

    try:
        d1 = datetime.strptime(check_in.text().strip(), '%d.%m.%Y').date()
        d2 = datetime.strptime(check_out.text().strip(), '%d.%m.%Y').date()
    except ValueError:
        message.setText('Дата — в формате ДД.ММ.ГГГГ')
        message.setStyleSheet('color: red;')
        timer.start(4000)
        return None

    if d2 <= d1:
        message.setText('Дата выезда должна быть позже даты заезда')
        message.setStyleSheet('color: red;')
        timer.start(4000)
        return None

    if p < 1 or p > 4:
        message.setText('Гостей должно быть от 1 до 4')
        message.setStyleSheet('color: red;')
        timer.start(4000)
        return None

    if c < -2147483648 or c > 2147483647:
        message.setText('Номер брони вне допустимого диапазона')
        message.setStyleSheet('color: red;')
        timer.start(4000)
        return None

    if len(guest.text().strip()) > 255:
        message.setText('Имя гостя — не более 255 символов')
        message.setStyleSheet('color: red;')
        timer.start(4000)
        return None
        
    return (c, guest.text().strip(), d1, d2, p, room.currentData())

# ======================================== кнопка "Добавить" ========================================

def add():
    data = check_forms()
    if data is None:
        return

    try:
        db('INSERT INTO bookings (code, guest_name, check_in, check_out, guests_count, fk_room) VALUES (%s, %s, %s, %s, %s, %s)', *data)
    except psycopg.errors.UniqueViolation:
        message.setText('Бронь с таким номером уже существует')
        message.setStyleSheet('color: red;')
        return
    except psycopg.errors.CheckViolation:
        message.setText('Недопустимые даты или число гостей')
        message.setStyleSheet('color: red;')
        return
    except psycopg.OperationalError:
        message.setText('Не удалось подключиться к базе данных')
        message.setStyleSheet('color: red;')
        return

    load_table()
    clear_form()
    message.setText('Бронь добавлена')
    message.setStyleSheet('color: green;')
    timer.start(4000)

# ======================================== кнопка "Изменить" ========================================

def edit():
    selected = table.selectedItems()
    if not selected:
        message.setText('Сначала выделите строку')
        message.setStyleSheet('color: red;')
        timer.start(4000)
        return

    data = check_forms()
    if data is None:
        return

    old_code = int(table.item(selected[0].row(), 0).text())

    try:
        db('UPDATE bookings SET code=%s, guest_name=%s, check_in=%s, check_out=%s, guests_count=%s, fk_room=%s WHERE code=%s', *data, old_code)
    except psycopg.errors.UniqueViolation:
        message.setText('Бронь с таким номером уже существует')
        message.setStyleSheet('color: red;')
        return
    except psycopg.errors.CheckViolation:
        message.setText('Недопустимые даты или число гостей')
        message.setStyleSheet('color: red;')
        return
    except psycopg.OperationalError:
        message.setText('Не удалось подключиться к базе данных')
        message.setStyleSheet('color: red;')
        return

    load_table()
    clear_form()
    message.setText('Бронь обновлена')
    message.setStyleSheet('color: green;')
    timer.start(4000)

# ======================================== кнопка "Удалить" ========================================

def delete():
    selected = table.selectedItems()
    if not selected:
        message.setText('Сначала выделите строку')
        message.setStyleSheet('color: red;')
        timer.start(4000)
        return

    answer = QMessageBox.question(window, 'Удаление', 'Удалить выбранную бронь?')
    if answer != QMessageBox.StandardButton.Yes:
        return

    old_code = int(table.item(selected[0].row(), 0).text())

    try:
        db('DELETE FROM bookings WHERE code=%s', old_code)
    except psycopg.OperationalError:
        message.setText('Не удалось подключиться к базе данных')
        message.setStyleSheet('color: red;')
        return
    
    load_table()
    clear_form()
    message.setText('Бронь удалена')
    message.setStyleSheet('color: green;')
    timer.start(4000)
    
# ======================================== вывод ========================================

table.cellClicked.connect(toggle_row)
table.itemSelectionChanged.connect(select_row)
button_add.clicked.connect(add)
button_edit.clicked.connect(edit)
button_delete.clicked.connect(delete)
button_clear.clicked.connect(clear_form)

if __name__ == '__main__':
    load_rooms()
    load_table()
    window.show()
    app.exec()
