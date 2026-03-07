import sys
import sqlite3
from PyQt5 import QtWidgets, QtCore, QtGui
from PyQt5.QtWidgets import QMessageBox, QInputDialog, QLineEdit, QComboBox, QVBoxLayout, QLabel, QDialog, QPushButton, QFormLayout, QHBoxLayout
from PyQt5.QtCore import Qt
from pril import Ui_MainWindow


class LoginDialog(QDialog):
    """Диалог авторизации"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Авторизация")
        self.setModal(True)
        self.setFixedSize(300, 150)
        
        layout = QVBoxLayout()
        
        # Поля для ввода
        form_layout = QFormLayout()
        
        self.login_edit = QLineEdit()
        self.login_edit.setPlaceholderText("Введите логин")
        form_layout.addRow("Логин:", self.login_edit)
        
        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.Password)
        self.password_edit.setPlaceholderText("Введите пароль")
        form_layout.addRow("Пароль:", self.password_edit)
        
        layout.addLayout(form_layout)
        
        # Кнопки
        buttons_layout = QHBoxLayout()
        
        self.ok_button = QPushButton("Войти")
        self.ok_button.clicked.connect(self.accept)
        self.ok_button.setDefault(True)
        
        self.cancel_button = QPushButton("Отмена")
        self.cancel_button.clicked.connect(self.reject)
        
        buttons_layout.addWidget(self.ok_button)
        buttons_layout.addWidget(self.cancel_button)
        
        layout.addLayout(buttons_layout)
        
        self.setLayout(layout)
    
    def getCredentials(self):
        """Возвращает введенные логин и пароль"""
        return self.login_edit.text(), self.password_edit.text()


class TicketCardDialog(QDialog):
    """Простое диалоговое окно карточки авиабилета"""
    
    def __init__(self, ticket_data, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Карточка авиабилета")
        self.setModal(True)
        self.setFixedSize(400, 300)
        
        layout = QVBoxLayout()
        
        # Заголовок
        title = QLabel(f"АВИАБИЛЕТ №{ticket_data[0]}")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: blue;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        form_layout = QFormLayout()
        form_layout.setLabelAlignment(Qt.AlignRight)
        
        form_layout.addRow("Маршрут:", QLabel(ticket_data[1]))
        form_layout.addRow("Конечный пункт:", QLabel(ticket_data[2]))
        form_layout.addRow("Тип самолета:", QLabel(ticket_data[3]))
        form_layout.addRow("Дата вылета:", QLabel(ticket_data[4]))
        form_layout.addRow("Место:", QLabel(str(ticket_data[5])))
        form_layout.addRow("Цена:", QLabel(f"{ticket_data[6]} руб."))
        
        layout.addLayout(form_layout)

        close_btn = QPushButton("Закрыть")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)
        
        self.setLayout(layout)


class MainWindow(QtWidgets.QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.tables = {
            "Авиабилеты": {
                "name": "Aviabileti",
                "columns": ["KodBileta", "Marschut", "KonechPunkt", "TipSamoleta", "DataVileta", "Mesto", "Cena"],
                "headers": ["Код билета", "Маршрут", "Конечный пункт", "Тип самолета", "Дата вылета", "Место", "Цена"]
            },
            "Клиенты": {
                "name": "Klienti",
                "columns": ["IDKlienta", "Family", "Imya", "Otchestvo", "Adres", "Gorod"],
                "headers": ["ID клиента", "Фамилия", "Имя", "Отчество", "Адрес", "Город"]
            },
            "Заказы": {
                "name": "Zakazi",
                "columns": ["NomerZakaza", "Klienti_IDKlienta", "Aviabileti_KodBileta", "Skidka", "DataZakaza"],
                "headers": ["Номер заказа", "ID клиента", "Код билета", "Скидка (%)", "Дата заказа"]
            }
        }
        
        self.current_table = "Авиабилеты"
        self.is_authenticated = False
        
        # Показываем диалог авторизации
        if not self.showLoginDialog():
            sys.exit()
        
        # Настраиваем интерфейс
        self.setupCustomUI()
        
        # Подключаем кнопки
        self.pushButton.clicked.connect(self.addRecord)     
        self.pushButton_2.clicked.connect(self.editRecord) 
        self.pushButton_3.clicked.connect(self.deleteRecord) 
        self.pushButton_4.clicked.connect(self.loadData)    
        self.pushButton_5.clicked.connect(self.close)       

        self.initDB()
        self.loadData()
        
        # Подключаем двойной клик по строке
        self.tableView.doubleClicked.connect(self.viewTicketCard)
    
    def showLoginDialog(self):
        """Показывает диалог авторизации"""
        dialog = LoginDialog(self)
        
        # Простая проверка (в реальном приложении нужно проверять в БД)
        for attempt in range(3):  # 3 попытки
            if dialog.exec_() == QDialog.Accepted:
                login, password = dialog.getCredentials()
                
                # Простая проверка (для примера)
                if login == "admin" and password == "admin":
                    self.is_authenticated = True
                    return True
                else:
                    QMessageBox.warning(self, "Ошибка", 
                        f"Неверный логин или пароль. Осталось попыток: {2-attempt}")
            else:
                return False
        
        QMessageBox.critical(self, "Ошибка", "Превышено количество попыток входа")
        return False
    
    def setupCustomUI(self):

        self.tableComboBox = QComboBox(self.centralwidget)
        self.tableComboBox.setGeometry(QtCore.QRect(10, 360, 100, 25))
        self.tableComboBox.addItems(["Авиабилеты", "Клиенты", "Заказы"])
        self.tableComboBox.currentIndexChanged.connect(self.changeTable)

        self.label = QtWidgets.QLabel("Выберите таблицу:", self.centralwidget)
        self.label.setGeometry(QtCore.QRect(10, 335, 150, 20))

        self.viewCardButton = QPushButton("Карточка билета", self.centralwidget)
        self.viewCardButton.setGeometry(QtCore.QRect(10, 400, 150, 30))
        self.viewCardButton.clicked.connect(self.viewTicketCard)

        self.pushButton.setGeometry(QtCore.QRect(170, 360, 111, 30))
        self.pushButton_2.setGeometry(QtCore.QRect(290, 360, 111, 30))
        self.pushButton_3.setGeometry(QtCore.QRect(410, 360, 111, 30))
        self.pushButton_4.setGeometry(QtCore.QRect(530, 360, 111, 30))
        self.pushButton_5.setGeometry(QtCore.QRect(650, 360, 81, 30))

        self.statusbar.showMessage("Пользователь: admin")
    
    def viewTicketCard(self):

        if self.current_table != "Авиабилеты":
            QMessageBox.information(self, "Информация", 
                "Карточка доступна только для таблицы Авиабилеты")
            return
        
        current_row = self.tableView.currentIndex().row()
        
        if current_row < 0:
            QMessageBox.warning(self, 'Предупреждение', 'Выберите авиабилет!')
            return
        
        try:

            ticket_data = []
            for col in range(7):
                item = self.model.item(current_row, col)
                if item:

                    if col == 6:
                        text = item.text().replace(" руб.", "")
                    else:
                        text = item.text()
                    ticket_data.append(text)
                else:
                    ticket_data.append("")
            

            dialog = TicketCardDialog(ticket_data, self)
            dialog.exec_()
            
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Ошибка: {str(e)}')
    
    def initDB(self):

        try:
            self.conn = sqlite3.connect('aviabase.db')
            self.cursor = self.conn.cursor()

            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS Aviabileti (
                    KodBileta INTEGER PRIMARY KEY,
                    Marschut VARCHAR(30),
                    KonechPunkt VARCHAR(45),
                    TipSamoleta VARCHAR(10),
                    DataVileta DATETIME,
                    Mesto INTEGER,
                    Cena INTEGER
                )''')

            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS Klienti (
                    IDKlienta INTEGER PRIMARY KEY,
                    Family VARCHAR(45),
                    Imya VARCHAR(45),
                    Otchestvo VARCHAR(60),
                    Adres VARCHAR(150),
                    Gorod VARCHAR(60)
                )''')

            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS Zakazi (
                    NomerZakaza INTEGER PRIMARY KEY,
                    Klienti_IDKlienta INTEGER NOT NULL,
                    Aviabileti_KodBileta INTEGER NOT NULL,
                    Skidka INTEGER,
                    DataZakaza DATETIME,
                    FOREIGN KEY (Klienti_IDKlienta) REFERENCES Klienti(IDKlienta),
                    FOREIGN KEY (Aviabileti_KodBileta) REFERENCES Aviabileti(KodBileta)
                )''')

            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS Users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    login VARCHAR(50) UNIQUE,
                    password VARCHAR(50),
                    role VARCHAR(20)
                )''')
            
            self.cursor.execute("SELECT COUNT(*) FROM Users WHERE login='admin'")
            if self.cursor.fetchone()[0] == 0:
                self.cursor.execute("INSERT INTO Users (login, password, role) VALUES (?, ?, ?)",
                                  ('admin', 'admin', 'administrator'))
            
            self.conn.commit()


            self.checkAndFillData()


            self.model = QtGui.QStandardItemModel(self)
            self.tableView.setModel(self.model)
            self.tableView.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
            self.tableView.setSelectionMode(QtWidgets.QAbstractItemView.SingleSelection)
            
            self.tableView.horizontalHeader().setStretchLastSection(True)
            
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Ошибка БД: {str(e)}')
    
    def checkAndFillData(self):
        """Заполняет таблицы данными, если они пустые"""
        self.cursor.execute("SELECT COUNT(*) FROM Aviabileti")
        if self.cursor.fetchone()[0] == 0:
            data = [
                (1, 'С остановками', 'Челябинск', 'Boeing-737', '2024-06-15 08:30:00', 15, 25000),
                (2, 'Прямой', 'Пермь', 'Airbus-A320', '2024-06-15 08:30:00', 15, 25000),
                (3, 'С остановками', 'Чебоксары', 'Boeing-777', '2024-06-17 10:15:00', 8, 65000),
                (4, 'С остановками', 'Якутск', 'Airbus-A380', '2024-06-18 16:20:00', 12, 45000),
                (5, 'С остановками', 'Астана', 'Boeing-787', '2024-06-19 12:00:00', 5, 55000),
            ]
            self.cursor.executemany("INSERT INTO Aviabileti VALUES (?,?,?,?,?,?,?)", data)

        self.cursor.execute("SELECT COUNT(*) FROM Klienti")
        if self.cursor.fetchone()[0] == 0:
            data = [
                (1, 'Иванов', 'Иван', 'Иванович', 'ул. Ленина, 10', 'Москва'),
                (2, 'Петров', 'Петр', 'Петрович', 'ул. Пушкина, 25', 'Москва'),
                (3, 'Сидорова', 'Мария', 'Сергеевна', 'пр. Мира, 15', 'Санкт-Петербург'),
            ]
            self.cursor.executemany("INSERT INTO Klienti VALUES (?,?,?,?,?,?)", data)

        self.cursor.execute("SELECT COUNT(*) FROM Zakazi")
        if self.cursor.fetchone()[0] == 0:
            data = [
                (1, 1, 1, 5, '2024-06-01 10:15:00'),
                (2, 2, 2, 0, '2024-06-02 11:30:00'),
                (3, 3, 3, 10, '2024-06-03 12:45:00'),
            ]
            self.cursor.executemany("INSERT INTO Zakazi VALUES (?,?,?,?,?)", data)
        
        self.conn.commit()
    
    def changeTable(self, index):

        self.current_table = self.tableComboBox.currentText()
        self.loadData()

        self.viewCardButton.setVisible(self.current_table == "Авиабилеты")
    
    def getCurrentTableInfo(self):
        return self.tables[self.current_table]
    
    def loadData(self):
        try:
            table_info = self.getCurrentTableInfo()
            table_name = table_info["name"]
            headers = table_info["headers"]
            
            self.cursor.execute(f"SELECT * FROM {table_name} ORDER BY {table_info['columns'][0]}")
            rows = self.cursor.fetchall()

            self.model.clear()
            self.model.setHorizontalHeaderLabels(headers)

            for row in rows:
                items = []
                for i, value in enumerate(row):
                    # Для цены добавляем "руб."
                    if self.current_table == "Авиабилеты" and i == 6:
                        text = f"{value} руб."
                    else:
                        text = str(value)
                    
                    item = QtGui.QStandardItem(text)
                    if i == 0:  # ID не редактируется
                        item.setEditable(False)
                        item.setTextAlignment(Qt.AlignCenter)
                    items.append(item)
                self.model.appendRow(items)

            for col in range(len(headers)):
                self.tableView.resizeColumnToContents(col)
            
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Ошибка загрузки: {str(e)}')
    
    def addRecord(self):

        table_info = self.getCurrentTableInfo()
        table_name = table_info["name"]
        columns = table_info["columns"]
        headers = table_info["headers"]

        dialog = QDialog(self)
        dialog.setWindowTitle(f"Добавить в {self.current_table}")
        dialog.setFixedSize(300, 400)
        layout = QVBoxLayout()
        
        scroll = QtWidgets.QScrollArea()
        scroll_widget = QtWidgets.QWidget()
        scroll_layout = QVBoxLayout()
        
        inputs = {}
        for i, (col, header) in enumerate(zip(columns, headers)):
            if i == 0:
                continue
            scroll_layout.addWidget(QLabel(f"{header}:"))
            line_edit = QLineEdit()
            scroll_layout.addWidget(line_edit)
            inputs[col] = line_edit
        
        scroll_widget.setLayout(scroll_layout)
        scroll.setWidget(scroll_widget)
        scroll.setWidgetResizable(True)
        layout.addWidget(scroll)

        btn_box = QtWidgets.QDialogButtonBox(
            QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
        btn_box.accepted.connect(dialog.accept)
        btn_box.rejected.connect(dialog.reject)
        layout.addWidget(btn_box)
        
        dialog.setLayout(layout)
        
        if dialog.exec_() == QtWidgets.QDialog.Accepted:
            try:
                values = []
                cols = []
                for col, edit in inputs.items():
                    if edit.text().strip():
                        values.append(edit.text().strip())
                        cols.append(col)
                
                if values:
                    placeholders = ','.join(['?' for _ in values])
                    query = f"INSERT INTO {table_name} ({','.join(cols)}) VALUES ({placeholders})"
                    self.cursor.execute(query, values)
                    self.conn.commit()
                    self.loadData()
                    QMessageBox.information(self, 'Успех', 'Запись добавлена!')
                else:
                    QMessageBox.warning(self, 'Предупреждение', 'Введите данные!')
            except Exception as e:
                QMessageBox.critical(self, 'Ошибка', str(e))
    
    def editRecord(self):

        current_row = self.tableView.currentIndex().row()
        if current_row < 0:
            QMessageBox.warning(self, 'Предупреждение', 'Выберите запись!')
            return
        
        table_info = self.getCurrentTableInfo()
        table_name = table_info["name"]
        columns = table_info["columns"]
        headers = table_info["headers"]
        
        record_id = self.model.item(current_row, 0).text()

        current_values = []
        for i in range(len(columns)):
            item = self.model.item(current_row, i)
            if item:
                text = item.text()
                if self.current_table == "Авиабилеты" and i == 6:
                    text = text.replace(" руб.", "")
                current_values.append(text)
            else:
                current_values.append("")

        dialog = QDialog(self)
        dialog.setWindowTitle(f"Изменить запись")
        dialog.setFixedSize(300, 400)
        layout = QVBoxLayout()
        
        scroll = QtWidgets.QScrollArea()
        scroll_widget = QtWidgets.QWidget()
        scroll_layout = QVBoxLayout()
        
        inputs = {}
        for i, (col, header, val) in enumerate(zip(columns, headers, current_values)):
            if i == 0:
                continue
            scroll_layout.addWidget(QLabel(f"{header}:"))
            line_edit = QLineEdit(val)
            scroll_layout.addWidget(line_edit)
            inputs[col] = line_edit
        
        scroll_widget.setLayout(scroll_layout)
        scroll.setWidget(scroll_widget)
        scroll.setWidgetResizable(True)
        layout.addWidget(scroll)
        
        btn_box = QtWidgets.QDialogButtonBox(
            QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
        btn_box.accepted.connect(dialog.accept)
        btn_box.rejected.connect(dialog.reject)
        layout.addWidget(btn_box)
        
        dialog.setLayout(layout)
        
        if dialog.exec_() == QtWidgets.QDialog.Accepted:
            try:
                updates = []
                values = []
                for col, edit in inputs.items():
                    if edit.text().strip():
                        updates.append(f"{col}=?")
                        values.append(edit.text().strip())
                
                if updates:
                    values.append(record_id)
                    query = f"UPDATE {table_name} SET {','.join(updates)} WHERE {columns[0]}=?"
                    self.cursor.execute(query, values)
                    self.conn.commit()
                    self.loadData()
                    QMessageBox.information(self, 'Успех', 'Запись изменена!')
                else:
                    QMessageBox.warning(self, 'Предупреждение', 'Нет данных для изменения!')
            except Exception as e:
                QMessageBox.critical(self, 'Ошибка', str(e))
    
    def deleteRecord(self):
        """Удаление записи"""
        current_row = self.tableView.currentIndex().row()
        if current_row < 0:
            QMessageBox.warning(self, 'Предупреждение', 'Выберите запись!')
            return
        
        table_info = self.getCurrentTableInfo()
        table_name = table_info["name"]
        columns = table_info["columns"]
        
        record_id = self.model.item(current_row, 0).text()
        record_desc = self.model.item(current_row, 1).text() if len(columns) > 1 else f"ID: {record_id}"
        
        reply = QMessageBox.question(self, 'Подтверждение', 
            f'Удалить запись "{record_desc}"?',
            QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            try:
                self.cursor.execute(f"DELETE FROM {table_name} WHERE {columns[0]}=?", (record_id,))
                self.conn.commit()
                self.loadData()
                QMessageBox.information(self, 'Успех', 'Запись удалена!')
            except Exception as e:
                QMessageBox.critical(self, 'Ошибка', str(e))
    
    def closeEvent(self, event):
        try:
            self.conn.close()
        except:
            pass
        event.accept()


def main():
    app = QtWidgets.QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
