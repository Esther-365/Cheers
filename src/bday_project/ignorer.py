from PySide6.QtWidgets import (QApplication, QMainWindow, QPushButton, QLabel, QVBoxLayout, QWidget)
from PySide6.QtCore import Qt, QTimer
import logging

logger = logging.getLogger(__name__)

class ClickableLabel(QLabel):  
    #Used a separate class so multiple labels can use the same mouse-click behavior while handling their own text.
    def __init__(self, text=""):
        super().__init__(text)
        self.setTextInteractionFlags(Qt.TextSelectableByMouse) #This allows you to highlight the text of the label using the mouse.


class MainWindow(QMainWindow):
    def __init__(self, name):
        super().__init__()
        self.name = name
        self.result = True

        self.setWindowTitle("Birthday Reminder")
        self.setFixedSize(390, 260)
        self.count = 20  # Countdown timer in seconds

        layout = QVBoxLayout()
        label = ClickableLabel(
            f"<div align='center'>" #This centers the text
            f"Y'all still on good terms?<br>"
            f"Still wanna wish <span style='color: #ff69b4;'>{name}</span> a <br> happy birthday?!"
        )#A little HTML to make the name appear pink. <br> breaks the line
        label.setWordWrap(True)
        label.setStyleSheet("font-size: 14pt; font-family: Courier New; font-weight:bold;")
        self.label2 = ClickableLabel( f"<div align='center'>" f"Sending {name}'s birthday message in <br> <b>{self.count}</b> seconds...")
        #<b> {self.count} </b> boldens the seconds
        #self.label2.setWordWrap(True)
        self.label2.setStyleSheet("font-size: 11pt; color: gray;")
        layout.addWidget(label,alignment=Qt.AlignCenter)
        layout.addWidget(self.label2, alignment= Qt.AlignCenter)

        button = QPushButton("Nah, we not cool anymore")
        button.setMinimumHeight(45)
        button.setStyleSheet("background-color: pink; color: black;font-size: 13pt;border-radius: 18px;")
        #border-radius determines how sharp the edges are
        button.clicked.connect(self.closewWindow) #self.close closes the window 
        layout.addWidget(button)

        self.timer = QTimer()
        self.timer.timeout.connect(self.countdown) #self.close closes the window
        self.timer.start(1000) # in milliseconds

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

    def closewWindow(self):
        self.close()
        self.result = False        

    def countdown(self):
        self.count -= 1
        self.label2.setText(
             f"<div align='center'>"
            f"Sending {self.name}'s birthday message in <br> <b>{self.count}</b> seconds...")

        if self.count == 0:
            self.timer.stop()
            self.close() #self.close closes the window
            #self.result = True


def toast_message(names):
    app = QApplication([])
    ignore_output = {}
    for n in names:
        window = MainWindow(n)
        window.show()
        app.exec()
        ignore_output[n] =window.result

    sorted_output = dict(sorted(ignore_output.items(), key = lambda item: not item[1]))
    app.quit()
    return sorted_output

#result = toast_message(["Test","Test2","Test3"])
#print(result)
