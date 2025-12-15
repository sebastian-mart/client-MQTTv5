import re

from PyQt5.QtWidgets import QMainWindow, QLabel, QWidget, QVBoxLayout, QLineEdit, QPlainTextEdit
import logging

from CustomExceptions import MQTTError
from mqtt import MQTT

logger = logging.getLogger(__name__)


class MainWindow(QMainWindow):
    def __init__(self, close_event, mqtt_connection : MQTT):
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

        self.mqtt_connection = mqtt_connection

    """Functie ce se ocupa de preluarea comenzii din textbox si prelucrarea ei"""

    def onExecute(self):
        command = self.user_input.text()
        logger.debug(command)
        if command:
            components = command.split(' ')
            if command == "exit":
                self.close_event.set()
            if components[0] == 'SUB':
                topic = components[1]
                self.mqtt_connection.subscribe(topic)
            if components[0] == 'PUB':
                try:
                    topic = components[1]
                    msg = components[2]
                    qos = components[3]
                    logger.debug(components)
                    self.mqtt_connection.publish(topic=topic, payload=msg, qos=qos, retain=False)
                except IndexError as i:
                    logger.warning("Format gresit mesaj PUB")
                except MQTTError as m:
                    logger.error("Eroare la trimitere mesaj "+ str(m))
                except Exception as e:
                    logger.error("Eroare neidentificata pt pub "+str(e))

            self.user_input.clear()


    def closeEvent(self, event):
        self.close_event.set()
        event.accept()