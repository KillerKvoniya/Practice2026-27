from PySide6.QtWidgets import *
from PySide6.QtCore import QTimer
from datetime import datetime
import psycopg

# ======================================== подключение ========================================

def db(query, *args):
    with psycopg.connect(
        dbname = 'rental',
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
window.resize(820, 525)
window.setWindowTitle('Учёт выдач инвентаря')
table = QTableWidget(0,8)
table.setHorizontalHeaderLabels(['№', 'Клиент', 'Примеч.', 'Оплата', 'Выдача', 'Возврат', 'Сумма', 'Инвентарь'])
table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
table.setColumnWidth(0, 45)   # Номер
table.setColumnWidth(1, 125)  # Клиент
table.setColumnWidth(2, 125)  # Примечание
table.setColumnWidth(3, 75)   # Оплата
table.setColumnWidth(4, 80)   # Дата выдачи
table.setColumnWidth(5, 80)   # Дата возврата
table.setColumnWidth(6, 65)   # Сумма
table.setColumnWidth(7, 150)  # Инвентарь

message = QLabel()

code = QLineEdit()
code.setPlaceholderText('Введите номер выдачи...')

client = QLineEdit()
client.setPlaceholderText('Введите клиента...')

note = QLineEdit()
note.setPlaceholderText('Введите примечание... (необяз.)')

pay = QComboBox()
pay.addItems(['Наличные', 'Карта', 'Перевод'])
pay.setCurrentIndex(-1)
pay.setPlaceholderText('Выберите способ оплаты...')

issue = QLineEdit()
issue.setPlaceholderText('Дата выдачи (ДД.ММ.ГГГГ)...')

back = QLineEdit()
back.setPlaceholderText('Дата возврата (ДД.ММ.ГГГГ)... (необяз.)')

amount = QLineEdit()
amount.setPlaceholderText('Введите сумму...')

inventory = QComboBox()
inventory.setCurrentIndex(-1)
inventory.setPlaceholderText('Выберите инвентарь...')

button_add = QPushButton('Добавить')
button_edit = QPushButton('Изменить')
button_delete = QPushButton('Удалить')
button_clear = QPushButton('Очистить')

# ======================================== макет ========================================

form1 = QFormLayout()
form1.addRow('Номер:', code)
form1.addRow('Клиент:', client)
form1.addRow('Примечание:', note)
form1.addRow('Оплата:', pay)

form2 = QFormLayout()
form2.addRow('Выдача:', issue)
form2.addRow('Возврат:', back)
form2.addRow('Сумма:', amount)
form2.addRow('Инвентарь:', inventory)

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
        rentals = db('''
                SELECT r.code, r.client, r.note, r.pay,
                to_char(r.issue_date, 'DD.MM.YYYY'), to_char(r.return_date, 'DD.MM.YYYY'),
                r.amount, i.inventory_name
                FROM rentals r
                JOIN inventory i ON i.inventory_id = r.fk_inventory
                ORDER BY r.rentals_id
            ''')
    except psycopg.OperationalError:
        message.setText('Не удалось подключиться к базе данных')
        message.setStyleSheet('color: red;')
        return

    table.setRowCount(len(rentals))

    for row, rental in enumerate(rentals):
        for col, value in enumerate(rental):
            text = '—' if value is None else str(value)
            table.setItem(row, col, QTableWidgetItem(text))

# ======================================== заполнение inventory ========================================

def load_inventory():
    try:
        items = db('''
                SELECT inventory_id, inventory_name 
                FROM inventory 
                ORDER BY inventory_name
            ''')
    except psycopg.OperationalError:
        message.setText('Не удалось подключиться к базе данных')
        message.setStyleSheet('color: red;')
        return

    for inventory_id, inventory_name in items:
        inventory.addItem(inventory_name, inventory_id)

    inventory.setCurrentIndex(-1)

# ======================================== очистка всего ========================================

def clear_form():
    code.clear()
    client.clear()
    note.clear()
    pay.setCurrentIndex(-1)
    issue.clear()
    back.clear()
    amount.clear()
    inventory.setCurrentIndex(-1)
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
    client.setText(table.item(r, 1).text())
    if table.item(r, 2).text() != '—':
        note.setText(table.item(r, 2).text())
    else:
        note.clear()
    pay.setCurrentText(table.item(r, 3).text())
    issue.setText(table.item(r, 4).text())
    if table.item(r, 5).text() != '—':
        back.setText(table.item(r, 5).text())
    else:
        back.clear()
    amount.setText(table.item(r, 6).text())
    inventory.setCurrentText(table.item(r, 7).text())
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
        message.setText('Заполните поле: Номер')
        message.setStyleSheet('color: red;')
        timer.start(4000)
        return None
    
    if not client.text().strip():
        message.setText('Заполните поле: Клиент')
        message.setStyleSheet('color: red;')
        timer.start(4000)
        return None

    if pay.currentIndex() == -1:
        message.setText('Заполните поле: Оплата')
        message.setStyleSheet('color: red;')
        timer.start(4000)
        return None

    if not issue.text().strip():
        message.setText('Заполните поле: Выдача')
        message.setStyleSheet('color: red;')
        timer.start(4000)
        return None

    if not amount.text().strip():
        message.setText('Заполните поле: Сумма')
        message.setStyleSheet('color: red;')
        timer.start(4000)
        return None

    if inventory.currentIndex() == -1:
        message.setText('Заполните поле: Инвентарь')
        message.setStyleSheet('color: red;')
        timer.start(4000)
        return None

    try:
        c = int(code.text())
        a = float(amount.text().replace(',', '.'))
    except ValueError:
        message.setText('Номер — целое число, сумма — число')
        message.setStyleSheet('color: red;')
        timer.start(4000)
        return None

    try:
        d1 = datetime.strptime(issue.text().strip(), '%d.%m.%Y').date()
        d2 = datetime.strptime(back.text().strip(), '%d.%m.%Y').date() if back.text().strip() else None
    except ValueError:
        message.setText('Дата — в формате ДД.ММ.ГГГГ')
        message.setStyleSheet('color: red;')
        timer.start(4000)
        return None

    if d2 is not None and d1 > d2:
        message.setText('Дата возврата не может быть раньше даты выдачи')
        message.setStyleSheet('color: red;')
        timer.start(4000)
        return None
        
    return (c, client.text().strip(), note.text().strip() or None, pay.currentText(), d1, d2, a, inventory.currentData())

# ======================================== кнопка "Добавить" ========================================

def add():
    data = check_forms()
    if data is None:
        return

    try:
        db('INSERT INTO rentals (code, client, note, pay, issue_date, return_date, amount, fk_inventory) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)', *data)
    except psycopg.errors.UniqueViolation:
        message.setText('Выдача с таким номером уже существует')
        message.setStyleSheet('color: red;')
        return
    except psycopg.errors.CheckViolation:
        message.setText('Недопустимая дата выдачи или сумма')
        message.setStyleSheet('color: red;')
        return
    except psycopg.OperationalError:
        message.setText('Не удалось подключиться к базе данных')
        message.setStyleSheet('color: red;')
        return

    load_table()
    clear_form()
    message.setText('Выдача добавлена')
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
        db('UPDATE rentals SET code=%s, client=%s, note=%s, pay=%s, issue_date=%s, return_date=%s, amount=%s, fk_inventory=%s WHERE code=%s', *data, old_code)
    except psycopg.errors.UniqueViolation:
        message.setText('Выдача с таким номером уже существует')
        message.setStyleSheet('color: red;')
        return
    except psycopg.errors.CheckViolation:
        message.setText('Недопустимая дата выдачи или сумма')
        message.setStyleSheet('color: red;')
        return
    except psycopg.OperationalError:
        message.setText('Не удалось подключиться к базе данных')
        message.setStyleSheet('color: red;')
        return

    load_table()
    clear_form()
    message.setText('Выдача обновлена')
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

    answer = QMessageBox.question(window, 'Удаление', 'Удалить выбранную выдачу?')
    if answer != QMessageBox.StandardButton.Yes:
        return

    old_code = int(table.item(selected[0].row(), 0).text())

    try:
        db('DELETE FROM rentals WHERE code=%s', old_code)
    except psycopg.OperationalError:
        message.setText('Не удалось подключиться к базе данных')
        message.setStyleSheet('color: red;')
        return
    
    load_table()
    clear_form()
    message.setText('Выдача удалена')
    message.setStyleSheet('color: green;')
    timer.start(4000)
    
# ======================================== вывод ========================================

table.cellClicked.connect(toggle_row)
table.itemSelectionChanged.connect(select_row)
button_add.clicked.connect(add)
button_edit.clicked.connect(edit)
button_delete.clicked.connect(delete)
button_clear.clicked.connect(clear_form)
load_inventory()
load_table()
window.show()
app.exec()