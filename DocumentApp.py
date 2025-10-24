import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QTextEdit,
                             QVBoxLayout, QHBoxLayout, QWidget,
                             QPushButton, QFileDialog, QMessageBox)

class SimpleTextEditor(QMainWindow):
    def __init__(self):
        super().__init__()
        self.initUI()

    def initUI(self):
        self.setWindowTitle('Простой текстовый редактор')
        self.setGeometry(100, 100, 800, 600)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()
        central_widget.setLayout(layout)

        button_layout = QHBoxLayout()

        self.save_btn = QPushButton('Сохранить')
        self.save_btn.clicked.connect(self.save_file)
        self.load_btn = QPushButton('Загрузить')
        self.load_btn.clicked.connect(self.load_file)
        self.undo_btn = QPushButton('Undo')
        self.undo_btn.clicked.connect(self.undo)
        self.redo_btn = QPushButton('Redo')
        self.redo_btn.clicked.connect(self.redo)
        self.bold_btn = QPushButton('Жирный')
        self.bold_btn.setCheckable(True)
        self.bold_btn.clicked.connect(self.toggle_bold)

        button_layout.addWidget(self.save_btn)
        button_layout.addWidget(self.load_btn)
        button_layout.addWidget(self.undo_btn)
        button_layout.addWidget(self.redo_btn)
        button_layout.addWidget(self.bold_btn)
        button_layout.addStretch()

        self.text_edit = QTextEdit()

        layout.addLayout(button_layout)
        layout.addWidget(self.text_edit)
        self.current_file = None

        self.text_edit.cursorPositionChanged.connect(self.update_buttons)
        self.text_edit.textChanged.connect(self.update_undo_redo_buttons)
        self.update_undo_redo_buttons()

    def toggle_bold(self):
        cursor = self.text_edit.textCursor()
        if cursor.hasSelection():
            format = cursor.charFormat()
            font = format.font()
            font.setBold(not font.bold())
            format.setFont(font)
            cursor.mergeCharFormat(format)
        else:
            format = cursor.charFormat()
            font = format.font()
            font.setBold(not font.bold())
            format.setFont(font)
            cursor.setCharFormat(format)

    def update_buttons(self):
        self.update_bold_button_state()
        self.update_undo_redo_buttons()

    def update_bold_button_state(self):
        cursor = self.text_edit.textCursor()
        format = cursor.charFormat()
        font = format.font()
        self.bold_btn.setChecked(font.bold())

    def save_file(self):
        filename, _ = QFileDialog.getSaveFileName(
            self, "Сохранить файл", "", "Текстовые файлы (*.txt)")
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as file:
                    file.write(self.text_edit.toPlainText())
                self.current_file = filename
                QMessageBox.information(self, "Успех", "Файл сохранен!")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка сохранения: {str(e)}")

    def load_file(self):
        filename, _ = QFileDialog.getOpenFileName(
            self, "Загрузить файл", "", "Текстовые файлы (*.txt)")
        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as file:
                    content = file.read()
                self.text_edit.setPlainText(content)
                self.current_file = filename
                QMessageBox.information(self, "Успех", "Файл загружен!")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка загрузки: {str(e)}")

    def undo(self):
        self.text_edit.undo()
        self.update_undo_redo_buttons()

    def redo(self):
        self.text_edit.redo()
        self.update_undo_redo_buttons()

    def update_undo_redo_buttons(self):
        self.undo_btn.setEnabled(self.text_edit.document().isUndoAvailable())
        self.redo_btn.setEnabled(self.text_edit.document().isRedoAvailable())

def main():
    app = QApplication(sys.argv)
    editor = SimpleTextEditor()
    editor.show()
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()