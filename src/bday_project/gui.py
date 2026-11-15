
from PySide6.QtWidgets import (
    QApplication, 
    QMainWindow, 
    QPushButton, 
    QPlainTextEdit,
    QLabel,
    QVBoxLayout,
    QWidget,
    QInputDialog
)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QFont
import logging

logger = logging.getLogger(__name__)
#QApplication is the main class that manages the GUI application's control flow and main settings. 
#QWidget is the base class for all UI objects in PySide6.

class ClickableLabel(QLabel):  
    #Used a separate class so multiple labels can use the same mouse-click behavior while handling their own text.
    def __init__(self, text=""):
        super().__init__(text)
        self.setTextInteractionFlags(Qt.TextSelectableByMouse) #This allows you to highlight the text of the label using the mouse.

    #def mouseDoubleClickEvent(self, event):
    #    self.setMouseTracking(True)
    #    #This function is the slot that will receive signal from the mouse double click event
    #    if event.button() == Qt.LeftButton:
    #        QApplication.clipboard().setText(self.text())#Copies the text of the widget to the clipboard when the left mouse button is double-clicked.        


class MainWindow(QMainWindow):
    def __init__(self,app,special_person):
        super().__init__() #Initializes the base class (QMainWindow) and sets up the main window.
        self.app = app
        self.special_person = special_person
        font = QFont("Lucida Handwriting",20)
        font.setBold(True) 

        self.setWindowTitle("Get Relationship") #Sets the title of the window.
        self.text = None
        self.Label = ClickableLabel(f"Today is {self.special_person}'s Birthday!!!")
        self.relationship = ClickableLabel("What's y'all vibe like?")
        self.User_input = QPlainTextEdit()
        self.User_input.setPlaceholderText("Type your relationship here...") #Sets a placeholder text in the QPlainTextEdit widget.
        button = QPushButton("Press Me!")

        self.Label.setFont(font) #Applies the font to the label.
        self.Label.setStyleSheet("color: pink;")
        self.relationship.setStyleSheet("font-size: 14pt;")
        self.User_input.setStyleSheet("font-size: 12pt;")
        #self.User_input.setMaximumHeight(200)
        button.setStyleSheet("background-color: pink; font-size: 14pt;color: black;")

        layout = QVBoxLayout() #This sets all the layout in a vertical manner.
        #layout.setSpacing(15) #This sets the spacing between the widgets in the layout.
        layout.setContentsMargins(10, 0, 10, 0) #It's clockwise starting from left

        layout.addWidget(self.Label, alignment=Qt.AlignCenter) #This adds the label to the layout and aligns it to the center of the window.
        layout.addWidget(self.relationship)
        layout.addWidget(self.User_input)
        layout.addWidget(button)
        

        button.setEnabled(False)
        #This connects the textChanged signal of the User_input widget to a lambda function that 
        #enables or disables the button based on whether there is any text in the User_input widget.
        self.User_input.textChanged.connect(
            lambda: button.setEnabled(bool(self.User_input.toPlainText()))
        )


        container = QWidget()
        container.setLayout(layout)

        self.setCentralWidget(container)
        self.setMinimumSize(QSize(550, 300)) #Sets a minimum size of the window

        button.clicked.connect(self.get_relationship)


    def get_relationship(self):
        #This function is the slot that will receive signal from the button
        self.text = self.User_input.toPlainText() #Retrieves the text from the User_input widget.
        #print(f"User input: {self.text}") #Prints the retrieved text to the console
        self.app.quit() #Closes the application when the button is clicked.

    def resolve_duplicate(name, matches):
        #matches is a list of (id, relationship) tuples with the same name.
        options = [f"{name} — {relationship}" for (person_id, relationship) in matches]
        choice, ok = QInputDialog.getItem(
            None,                          # parent widget
            "Which one?",                  # window title
            f"Multiple people named {name} found. Which one?",  # prompt label
            options,                       # the dropdown choices
            0,                              # default selected index
            False                           # editable = False (dropdown only, no free typing)
        )

        if not ok:
            return None  # user hit Cancel

        chosen_index = options.index(choice)
        return matches[chosen_index][0]  # return that candidate's id

    
def run_gui(bday_list):
    app = QApplication.instance() or QApplication([]) #To use command-line arguments, you can pass sys.argv instead of an empty list.
    results = {}
    for i in bday_list:
        window = MainWindow(app, i) #Creates an instance of the MainWindow class.
        window.show() #Windows are hidden by default, so you need to call .show() 
        status = app.exec() #Starts the application's event loop. If status is 0, it means the application exited normally; if it's non-zero, it indicates an error occurred.
        results[i] = window.text
    return results

