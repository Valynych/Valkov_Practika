import sys
import sqlite3
from PyQt5 import QtWidgets, QtCore, QtGui
from PyQt5.QtWidgets import QMessageBox, QInputDialog, QLineEdit
from PyQt5.QtCore import Qt
from pril import Ui_MainWindow


class MainWindow(QtWidgets.QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.pushButton.clicked.connect(self.addRecord)     
        self.pushButton_2.clicked.connect(self.editRecord) 
        self.pushButton_3.clicked.connect(self.deleteRecord) 
        self.pushButton_4.clicked.connect(self.loadData)    
        self.pushButton_5.clicked.connect(self.close)       

        self.initDB()
        self.loadData()
    
    def initDB(self):
        """Инициализация базы данных"""
        self.conn = sqlite3.connect('mydatabase.db')
        self.cursor = self.conn.cursor()

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL)''')
        self.conn.commit()

        self.model = QtGui.QStandardItemModel(self)
        self.model.setHorizontalHeaderLabels(['ID', 'Имя'])
        self.tableView.setModel(self.model)

        self.tableView.horizontalHeader().setSectionResizeMode(0, QtWidgets.QHeaderView.ResizeToContents)
        self.tableView.horizontalHeader().setSectionResizeMode(1, QtWidgets.QHeaderView.Stretch)

        self.tableView.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.tableView.setSelectionMode(QtWidgets.QAbstractItemView.SingleSelection)
    
    def loadData(self):

        try:
            self.cursor.execute("SELECT * FROM users ORDER BY id")
            rows = self.cursor.fetchall()

            self.model.removeRows(0, self.model.rowCount())

            for row in rows:
                items = [
                    QtGui.QStandardItem(str(row[0])),
                    QtGui.QStandardItem(row[1])]
                items[0].setEditable(False)
                items[0].setTextAlignment(Qt.AlignCenter) 
                self.model.appendRow(items)

            self.tableView.resizeColumnToContents(0)
            
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Ошибка при загрузке данных: {str(e)}')
    
    def addRecord(self):
        name, ok = QInputDialog.getText(
            self, 'Добавить запись', 
            'Введите имя:',
            QLineEdit.Normal)
        
        if ok and name.strip():
            try:
                self.cursor.execute(
                    "INSERT INTO users (name) VALUES (?)", 
                    (name.strip(),))
                self.conn.commit()
                self.loadData()
                QMessageBox.information(
                    self, 'Успех', 
                    'Запись успешно добавлена!')
            except Exception as e:
                QMessageBox.critical(
                    self, 'Ошибка', 
                    f'Не удалось добавить запись: {str(e)}')
        elif ok:
            QMessageBox.warning(
                self, 'Предупреждение', 
                'Имя не может быть пустым!')
    
    def editRecord(self):
        current_row = self.tableView.currentIndex().row()
        
        if current_row < 0:
            QMessageBox.warning(
                self, 'Предупреждение', 
                'Выберите запись для изменения!')
            return

        record_id = self.model.item(current_row, 0).text()
        current_name = self.model.item(current_row, 1).text()

        name, ok = QInputDialog.getText(
            self, 'Изменить запись', 
            'Введите новое имя:', 
            QLineEdit.Normal, 
            current_name)
        
        if ok and name.strip():
            try:
                self.cursor.execute(
                    "UPDATE users SET name = ? WHERE id = ?", 
                    (name.strip(), record_id))
                self.conn.commit()
                self.loadData()
                QMessageBox.information(
                    self, 'Успех', 
                    'Запись успешно изменена!')
            except Exception as e:
                QMessageBox.critical(
                    self, 'Ошибка', 
                    f'Не удалось изменить запись: {str(e)}')
        elif ok:
            QMessageBox.warning(
                self, 'Предупреждение', 
                'Имя не может быть пустым!')
    
    def deleteRecord(self):
        current_row = self.tableView.currentIndex().row()
        
        if current_row < 0:
            QMessageBox.warning(
                self, 'Предупреждение', 
                'Выберите запись для удаления!')
            return

        record_id = self.model.item(current_row, 0).text()
        record_name = self.model.item(current_row, 1).text()
    
        reply = QMessageBox.question(
            self, 'Подтверждение', 
            f'Вы уверены, что хотите удалить запись "{record_name}"?',
            QMessageBox.Yes | QMessageBox.No, 
            QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            try:
                self.cursor.execute("DELETE FROM users WHERE id = ?", (record_id,))
                self.conn.commit()

                if self.cursor.rowcount > 0:
                    self.loadData()
                    QMessageBox.information(
                        self, 'Успех', 
                        'Запись успешно удалена!')
                else:
                    QMessageBox.warning(
                        self, 'Предупреждение', 
                        'Запись не найдена в базе данных!')
                    self.loadData()                    
            except Exception as e:
                QMessageBox.critical(
                    self, 'Ошибка', 
                    f'Не удалось удалить запись: {str(e)}')    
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
