from PyQt5.QtWidgets import QMainWindow, QLabel, QWidget, QVBoxLayout, QLineEdit, QPlainTextEdit
import logging

from mqtt import MQTT

logger = logging.getLogger(__name__)


class MainWindow(QMainWindow):
    def __init__(self,close_event, mqtt_coection : MQTT):
        super().__init__()
        self.close_event = close_event
        self.setWindowTitle("App")
        self.setGeometry(600, 250, 800, 500)
        self.setStyleSheet("background-color: gray;")

        self.output = QPlainTextEdit(self)
        self.output.resize(780, 400)
        self.output.setStyleSheet("background-color: white")
        self.output.setReadOnly(True)
        self.output.move(10, 30)

        self.user_input = QLineEdit(self)
        self.user_input.resize(780, 30)
        self.user_input.move(10, 450)
        self.user_input.setStyleSheet("background-color: white")
        self.user_input.setFocus()
        self.user_input.returnPressed.connect(self.onExecute)
        logger.debug("S-a deschis fereastra principala")

        self.mqtt_coection = mqtt_coection

    """Functie ce se ocupa de preluarea comenzii din textbox si prelucrarea ei"""

    def onExecute(self):
        command = self.user_input.text()
        if command:
            if command == "exit":
                self.close_event.set()
            self.mqtt_coection.subscribe(command)
            #TODO logica de executare a comenzii introduse

            self.user_input.clear()


    def closeEvent(self, event):
        self.close_event.set()
        event.accept()