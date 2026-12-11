from PySide6.QtWidgets import *
from PySide6.QtCore import QTimer
import psycopg

# ======================================== подключение ========================================

def db(query, *args):
    with psycopg.connect(
        dbname = 'print_editions',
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
window.resize(670, 525)
window.setWindowTitle('Учёт печатных изданий')
table = QTableWidget(0,8)
table.setHorizontalHeaderLabels(['Код', 'Название', 'Автор', 'Вид', 'Год', 'Стр.', 'Цена', 'Издат.'])
table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
table.setColumnWidth(0, 35)   # Код
table.setColumnWidth(1, 160)  # Название
table.setColumnWidth(2, 100)  # Автор
table.setColumnWidth(3, 60)   # Вид
table.setColumnWidth(4, 35)   # Год
table.setColumnWidth(5, 40)   # Страниц
table.setColumnWidth(6, 50)   # Цена
table.setColumnWidth(7, 130)  # Издательство

message = QLabel()

code = QLineEdit()
code.setPlaceholderText('Введите код...')

title = QLineEdit()
title.setPlaceholderText('Введите название издания...')

author = QLineEdit()
author.setPlaceholderText('Введите автора... (необяз.)')

kind = QComboBox()
kind.addItems(['Книга', 'Журнал', 'Газета'])
kind.setCurrentIndex(-1)
kind.setPlaceholderText('Выберите вид издания...')

year = QLineEdit()
year.setPlaceholderText('Введите год издания...')

pages = QLineEdit()
pages.setPlaceholderText('Введите количество страниц...')

price = QLineEdit()
price.setPlaceholderText('Введите цену...')

publisher = QComboBox()
publisher.setCurrentIndex(-1)
publisher.setPlaceholderText('Выберите издательство...')

button_add = QPushButton('Добавить')
button_edit = QPushButton('Изменить')
button_delete = QPushButton('Удалить')
button_clear = QPushButton('Очистить')

# ======================================== макет ========================================

form1 = QFormLayout()
form1.addRow('Код:', code)
form1.addRow('Название:', title)
form1.addRow('Автор:', author)
form1.addRow('Вид:', kind)

form2 = QFormLayout()
form2.addRow('Год:', year)
form2.addRow('Страниц:', pages)
form2.addRow('Цена:', price)
form2.addRow('Издательство:', publisher)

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
        publications = db('''
                SELECT e.code, e.title, e.author, e.kind,
                e.year_publication, e.pages, e.price, p.publishers_name
                FROM editions e
                
                JOIN publishers p ON p.publishers_id = e.fk_publisher
                ORDER BY e.editions_id
            ''')
    except psycopg.OperationalError:
        message.setText('Не удалось подключиться к базе данных')
        message.setStyleSheet('color: red;')
        return

    table.setRowCount(len(publications))

    for row, publication in enumerate(publications):
        for col, value in enumerate(publication):
            text = '—' if value is None else str(value)
            table.setItem(row, col, QTableWidgetItem(text))

# ======================================== заполнение publisher ========================================

def load_publishers():
    try:
        publishers = db('''
                SELECT publishers_id, publishers_name 
                FROM publishers 
                ORDER BY publishers_name
            ''')
    except psycopg.OperationalError:
        message.setText('Не удалось подключиться к базе данных')
        message.setStyleSheet('color: red;')
        return

    for publisher_id, publisher_name in publishers:
        publisher.addItem(publisher_name, publisher_id)

    publisher.setCurrentIndex(-1)

# ======================================== очистка всего ========================================

def clear_form():
    code.clear()
    title.clear()
    author.clear()
    kind.setCurrentIndex(-1)
    year.clear()
    pages.clear()
    price.clear()
    publisher.setCurrentIndex(-1)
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
    title.setText(table.item(r, 1).text())
    if table.item(r, 2).text() != '—':
        author.setText(table.item(r, 2).text())
    else:
        author.clear()
    kind.setCurrentText(table.item(r, 3).text())
    year.setText(table.item(r, 4).text())
    pages.setText(table.item(r, 5).text())
    price.setText(table.item(r, 6).text())
    publisher.setCurrentText(table.item(r, 7).text())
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
        message.setText('Заполните поле: Код')
        message.setStyleSheet('color: red;')
        timer.start(4000)
        return None
    
    if not title.text().strip():
        message.setText('Заполните поле: Название')
        message.setStyleSheet('color: red;')
        timer.start(4000)
        return None

    if kind.currentIndex() == -1:
        message.setText('Заполните поле: Вид')
        message.setStyleSheet('color: red;')
        timer.start(4000)
        return None

    if not year.text().strip():
        message.setText('Заполните поле: Год')
        message.setStyleSheet('color: red;')
        timer.start(4000)
        return None

    if not pages.text().strip():
        message.setText('Заполните поле: Страниц')
        message.setStyleSheet('color: red;')
        timer.start(4000)
        return None

    if not price.text().strip():
        message.setText('Заполните поле: Цена')
        message.setStyleSheet('color: red;')
        timer.start(4000)
        return None

    if publisher.currentIndex() == -1:
        message.setText('Заполните поле: Издательство')
        message.setStyleSheet('color: red;')
        timer.start(4000)
        return None

    try:
        c = int(code.text())
        y = int(year.text())
        p = int(pages.text())
        pr = float(price.text().replace(',', '.'))
    except ValueError:
        message.setText('Код, год и страницы — целые числа, цена — число')
        message.setStyleSheet('color: red;')
        timer.start(4000)
        return None

    return (c, title.text().strip(), author.text().strip() or None, kind.currentText(), y, p, pr, publisher.currentData())

# ======================================== кнопка "Добавить" ========================================

def add():
    data = check_forms()
    if data is None:
        return

    try:
        db('INSERT INTO editions (code, title, author, kind, year_publication, pages, price, fk_publisher) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)', *data)
    except psycopg.errors.UniqueViolation:
        message.setText('Издание с таким кодом уже существует')
        message.setStyleSheet('color: red;')
        return
    except psycopg.errors.CheckViolation:
        message.setText('Недопустимый год, страницы, цена')
        message.setStyleSheet('color: red;')
        return
    except psycopg.OperationalError:
        message.setText('Не удалось подключиться к базе данных')
        message.setStyleSheet('color: red;')
        return

    load_table()
    clear_form()
    message.setText('Издание добавлено')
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
        db('UPDATE editions SET code=%s, title=%s, author=%s, kind=%s, year_publication=%s, pages=%s, price=%s, fk_publisher=%s WHERE code=%s', *data, old_code)
    except psycopg.errors.UniqueViolation:
        message.setText('Издание с таким кодом уже существует')
        message.setStyleSheet('color: red;')
        return
    except psycopg.errors.CheckViolation:
        message.setText('Недопустимый год, страницы, цена')
        message.setStyleSheet('color: red;')
        return
    except psycopg.OperationalError:
        message.setText('Не удалось подключиться к базе данных')
        message.setStyleSheet('color: red;')
        return

    load_table()
    clear_form()
    message.setText('Издание обновлено')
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

    answer = QMessageBox.question(window, 'Удаление', 'Удалить выбранное издание?')
    if answer != QMessageBox.StandardButton.Yes:
        return

    old_code = int(table.item(selected[0].row(), 0).text())

    try:
        db('DELETE FROM editions WHERE code=%s', old_code)
    except psycopg.OperationalError:
        message.setText('Не удалось подключиться к базе данных')
        message.setStyleSheet('color: red;')
        return
    
    load_table()
    clear_form()
    message.setText('Издание удалено')
    message.setStyleSheet('color: green;')
    timer.start(4000)
    
# ======================================== вывод ========================================

table.cellClicked.connect(toggle_row)
table.itemSelectionChanged.connect(select_row)
button_add.clicked.connect(add)
button_edit.clicked.connect(edit)
button_delete.clicked.connect(delete)
button_clear.clicked.connect(clear_form)
load_publishers()
load_table()
window.show()
app.exec()