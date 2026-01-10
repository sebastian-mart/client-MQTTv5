import re
from os import close

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QMainWindow, QLabel, QWidget, QVBoxLayout, QLineEdit, QPlainTextEdit
import logging

import pcStats
from CustomExceptions import MQTTError
from mqtt import MQTT

logger = logging.getLogger(__name__)


#Lista parametrilor PC-ului care pot fi trimisi prin pub-uri
pc_info = ['temp','cpu','ram','swap']


class MainWindow(QMainWindow):
    def __init__(self, close_event, mqtt_connection : MQTT, username):
        super().__init__()
        self.close_event = close_event
        self.setWindowTitle("App")
        self.setGeometry(600, 250, 800, 500)
        self.setStyleSheet("background-color: gray;")
        self.setWindowFlags(Qt.Window | Qt.CustomizeWindowHint | Qt.WindowMinimizeButtonHint | Qt.WindowMaximizeButtonHint)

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

        #Petru a fi inclus in topic la trimiterea pub-urilor
        self.username=username

    """Functie ce se ocupa de preluarea comenzii din textbox si prelucrarea ei"""

    def onExecute(self):
        command = self.user_input.text()
        logger.debug(command)
        if command:
            components = command.split(' ')
            if command == "exit":
                self.set_close_event()
            try:
                if components[0] == 'SUB':
                    topic = components[1]

                    # topicul este de forma Username/InfoPC
                    split_topic = topic.split('/')
                    usr = split_topic[0]
                    infoPC = split_topic[1]
                    qos = 2
                    safe = False  # Daca se foloseste optinuea -s se da subscribe la Will/Username
                    if len(components) >= 4 and '-q' in components:
                        qos = int(components[components.index('-q')+1])
                    if len(components) >= 3 and '-s' in components:
                        self.mqtt_connection.subscribe(topic='Will/' + usr)
                    self.mqtt_connection.subscribe(topic=topic, qos=qos)
            except IndexError as i:
                logger.warning("Format gresit mesaj SUB")
            except MQTTError as m:
                logger.error("Eroare la trimitere mesaj "+ str(m))
            except Exception as e:
                logger.error("Eroare neidentificata pt sub "+str(e))



            if components[0] == 'PUB':
                try:
                    topic = components[1]
                    qos = components[2]
                    retain = False
                    if '-r' in components:
                        retain = True
                    logger.debug(components)
                    if topic in pc_info:
                        if topic == 'temp':
                            msg = pcStats.get_cpu_temp()
                        elif topic == 'cpu':
                            msg = pcStats.get_cpu_util()
                        elif topic == 'ram':
                            msg,_ = pcStats.get_ram_info()
                        elif topic == 'swap':
                            msg,_ = pcStats.get_swap_used()
                        self.mqtt_connection.publish(topic=self.username + '/' +  topic, payload=self.username + ', ' + topic + ': ' + str(msg), qos=qos, retain=retain)
                    else:
                        logger.warning("Format gresit mesaj PUB")
                except IndexError as i:
                    logger.warning("Format gresit mesaj PUB")
                except MQTTError as m:
                    logger.error("Eroare la trimitere mesaj "+ str(m))
                except Exception as e:
                    logger.error("Eroare neidentificata pt pub "+str(e))

            self.user_input.clear()

    def set_close_event(self):
        self.close_event.set()


    def closeEvent(self, event):
        self.set_close_event()
        logger.debug("intrat in closeEvent mainwindow")
        if self.close_event.is_set():
            logger.debug("close_event este setat")
            event.accept()