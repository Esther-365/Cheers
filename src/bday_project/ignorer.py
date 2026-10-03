from PySide6.QtWidgets import (QApplication, QMainWindow, QPushButton, QLabel, QVBoxLayout,QWidget)
from PySide6.QtCore import Qt

class ClickableLabel(QLabel):  
    #Used a separate class so multiple labels can use the same mouse-click behavior while handling their own text.
    def __init__(self, text=""):
        super().__init__(text)
        self.setTextInteractionFlags(Qt.TextSelectableByMouse) #This allows you to highlight the text of the label using the mouse.


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Birthday Reminder")
        self.setFixedSize(400, 200)

        layout = QVBoxLayout()
        label = ClickableLabel("Y'all still on good terms? Still wanna wish them a happy birthday?!")
        label.setWordWrap(True)
        layout.addWidget(label)

        button = QPushButton("Nah, we not cool anymore")
        button.clicked.connect(self.close) #self.close closes the window 
        layout.addWidget(button)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

    

def toast_message():
    app = QApplication([])
    window = MainWindow()
    window.show()
    app.exec()

toast_message()
#msg = f"Y'all still on good terms? Still wanna wish {name} a happy birthday?!"
