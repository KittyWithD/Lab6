import sys
import json
import os
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QTableWidget, QTableWidgetItem,
                             QPushButton, QComboBox, QLineEdit, QLabel,
                             QMessageBox, QHeaderView, QFormLayout, QGroupBox)
from datetime import datetime

class LibraryApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.data_file = 'books.json'
        self.initUI()
        self.loadBooks()

    def initUI(self):
        self.setWindowTitle('Учет книг в библиотеке')
        self.setGeometry(100, 100, 800, 600)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)

        form_group = QGroupBox("Добавить новую книгу")
        form_layout = QFormLayout()

        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Введите название книги")

        self.author_input = QLineEdit()
        self.author_input.setPlaceholderText("Введите автора")

        self.year_input = QLineEdit()
        self.year_input.setPlaceholderText("Введите год издания")

        self.genre_combo = QComboBox()
        genres = ["Художественная литература", "Научная литература", "Фантастика",
                  "Детектив", "Роман", "Поэзия", "Драма", "Комедия", "Историческая",
                  "Биография", "Техническая", "Учебная", "Другое"]
        self.genre_combo.addItems(genres)

        form_layout.addRow("Название:", self.title_input)
        form_layout.addRow("Автор:", self.author_input)
        form_layout.addRow("Год издания:", self.year_input)
        form_layout.addRow("Жанр:", self.genre_combo)

        form_group.setLayout(form_layout)
        main_layout.addWidget(form_group)

        buttons_layout = QHBoxLayout()

        self.add_button = QPushButton('Добавить книгу')
        self.add_button.clicked.connect(self.addBook)

        self.delete_button = QPushButton('Удалить книгу')
        self.delete_button.clicked.connect(self.deleteBook)

        buttons_layout.addWidget(self.add_button)
        buttons_layout.addWidget(self.delete_button)

        main_layout.addLayout(buttons_layout)

        self.books_table = QTableWidget()
        self.books_table.setColumnCount(5)
        self.books_table.setHorizontalHeaderLabels(['ID', 'Название', 'Автор', 'Год', 'Жанр'])

        header = self.books_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.Stretch)

        self.books_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.books_table.setEditTriggers(QTableWidget.NoEditTriggers)

        main_layout.addWidget(QLabel("Список книг:"))
        main_layout.addWidget(self.books_table)

        self.statusBar().showMessage('Готово к работе')

    def loadBooks(self):
        books = self.readData()
        self.displayBooks(books)

    def readData(self):
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r', encoding='utf-8') as file:
                    return json.load(file)
            return []
        except Exception as e:
            QMessageBox.warning(self, 'Ошибка', f'Не удалось загрузить данные: {str(e)}')
            return []

    def saveData(self, books):
        try:
            with open(self.data_file, 'w', encoding='utf-8') as file:
                json.dump(books, file, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Не удалось сохранить данные: {str(e)}')
            return False

    def displayBooks(self, books):
        self.books_table.setRowCount(len(books))
        for row, book in enumerate(books):
            self.books_table.setItem(row, 0, QTableWidgetItem(str(book.get('id', row + 1))))
            self.books_table.setItem(row, 1, QTableWidgetItem(book.get('title', '')))
            self.books_table.setItem(row, 2, QTableWidgetItem(book.get('author', '')))
            self.books_table.setItem(row, 3, QTableWidgetItem(str(book.get('year', ''))))
            self.books_table.setItem(row, 4, QTableWidgetItem(book.get('genre', '')))
        self.updateStatus()

    def addBook(self):
        title = self.title_input.text().strip()
        author = self.author_input.text().strip()
        year = self.year_input.text().strip()
        genre = self.genre_combo.currentText()

        if not title or not author or not year:
            QMessageBox.warning(self, 'Ошибка', 'Заполните все обязательные поля!')
            return

        try:
            year_int = int(year)
            if year_int < 1000 or year_int > datetime.now().year:
                raise ValueError
        except ValueError:
            QMessageBox.warning(self, 'Ошибка', 'Введите корректный год издания!')
            return

        books = self.readData()
        new_book = {
            'id': len(books) + 1,
            'title': title,
            'author': author,
            'year': year_int,
            'genre': genre
        }
        books.append(new_book)
        if self.saveData(books):
            self.loadBooks()
            self.clearFields()
            self.statusBar().showMessage(f'Книга "{title}" успешно добавлена')

    def deleteBook(self):
        current_row = self.books_table.currentRow()

        if current_row == -1:
            QMessageBox.warning(self, 'Ошибка', 'Выберите книгу для удаления!')
            return

        book_id = int(self.books_table.item(current_row, 0).text())
        book_title = self.books_table.item(current_row, 1).text()
        reply = QMessageBox.question(
            self, 'Подтверждение удаления',
            f'Вы уверены, что хотите удалить книгу "{book_title}"?',
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            books = self.readData()
            books = [book for book in books if book['id'] != book_id]
            for i, book in enumerate(books, 1):
                book['id'] = i
            if self.saveData(books):
                self.loadBooks()
                self.statusBar().showMessage(f'Книга "{book_title}" удалена')

    def clearFields(self):
        self.title_input.clear()
        self.author_input.clear()
        self.year_input.clear()
        self.genre_combo.setCurrentIndex(0)
        self.title_input.setFocus()

    def updateStatus(self):
        count = self.books_table.rowCount()
        self.statusBar().showMessage(f'Всего книг в библиотеке: {count}')

    def searchBooks(self, query):
        books = self.readData()
        if query:
            query = query.lower()
            filtered_books = [
                book for book in books
                if query in book['title'].lower() or
                   query in book['author'].lower() or
                   query in book['genre'].lower()
            ]
            self.displayBooks(filtered_books)
        else:
            self.displayBooks(books)

def main():
    app = QApplication(sys.argv)

    app.setStyleSheet("""
        QMainWindow {
            background-color: #f5f5f5;
        }
        QGroupBox {
            font-weight: bold;
            font-size: 12px;
            margin-top: 10px;
            padding-top: 10px;
            border: 1px solid #cccccc;
            border-radius: 5px;
        }
        QTableWidget {
            gridline-color: #d0d0d0;
            selection-background-color: #e3f2fd;
            border: 1px solid #cccccc;
            border-radius: 3px;
        }
        QLineEdit {
            padding: 5px;
            border: 1px solid #cccccc;
            border-radius: 3px;
        }
        QLineEdit:focus {
            border-color: #4CAF50;
        }
        QComboBox {
            padding: 5px;
            border: 1px solid #cccccc;
            border-radius: 3px;
        }
        QHeaderView::section {
            background-color: #e0e0e0;
            padding: 5px;
            border: 1px solid #cccccc;
            font-weight: bold;
        }
    """)

    window = LibraryApp()
    window.show()
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()