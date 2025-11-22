from PyQt5.QtWidgets import QWidget, QLineEdit, QPushButton, QVBoxLayout, QLabel, QCheckBox
import messageBoxes
import logging
from mqtt import MQTT
import re

logger = logging.getLogger(__name__)

class LoginWindow(QWidget):
    def __init__(self,close_event):
        super().__init__()
        self.mqtt:MQTT= None
        self.close_event = close_event
        self.setWindowTitle("Login")
        self.setGeometry(800, 300, 400, 200)
        self.setStyleSheet("background-color: gray")
        # self.setStyleSheet("background-color: gray;color: solid black;border:1px solid white;")

        self.brokerAddress = QLineEdit(self)
        self.brokerAddress.setPlaceholderText("Broker Address")
        self.brokerAddress.setStyleSheet("background-color: white")

        self.clientID = QLineEdit(self)
        self.clientID.setPlaceholderText("Client ID")
        self.clientID.setStyleSheet("background-color: white")

        self.username = QLineEdit(self)
        self.username.setPlaceholderText("Username")
        self.username.setStyleSheet("background-color: white")

        self.password = QLineEdit(self)
        self.password.setPlaceholderText("Password")
        self.password.setStyleSheet("background-color: white")
        self.password.setEchoMode(QLineEdit.Password)

        self.lastWill = QLineEdit(self)
        self.lastWill.setStyleSheet("background-color: white")
        self.lastWill.setPlaceholderText("lastWill")
        self.lastWill.returnPressed.connect(self.connect)

        self.cleanSessionCheckBox= QCheckBox("Clean Session",self)
        self.cleanSessionCheckBox.setChecked(False)

        self.willRetainCheckBox = QCheckBox("Will retain", self)
        self.willRetainCheckBox.setChecked(False)

        self.button = QPushButton("Login")
        self.button.clicked.connect(self.connect)



        layout = QVBoxLayout()
        layout.addWidget(QLabel("Enter credentials"))
        layout.addWidget(self.brokerAddress)
        layout.addWidget(self.clientID)
        layout.addWidget(self.username)
        layout.addWidget(self.password)
        layout.addWidget(self.lastWill)
        layout.addWidget(self.cleanSessionCheckBox)
        layout.addWidget(self.willRetainCheckBox)
        layout.addWidget(self.button)


        self.setLayout(layout)

    """Aici se va face apelul la functia de conectare la server MQTT"""
    def connect(self):
        match = bool(re.fullmatch(r"(([a-zA-Z0-9-]+\.){1,3}[a-zA-Z]{1,6})",self.brokerAddress.text()))
        if match and self.password.text() and self.lastWill.text() and self.username.text() and self.clientID.text():
            self.mqtt=MQTT(host=self.brokerAddress.text(),clientID=self.clientID.text(),close_event=self.close_event)
            err = self.mqtt.connect_ext(username=self.username.text(),password=self.password.text(),lastWill=self.lastWill.text(),
                              willRetain=self.willRetainCheckBox.isChecked(),cleanSession=self.cleanSessionCheckBox.isChecked())
            logger.debug("conectare cu cod "+str(err))
            if err != 0:
                logger.critical("Conectare esuata la server MQTT")
                self.close_event.set()
            else:
                logger.debug("Conectare Cu succes la server MQTT")
                # daca,conectarea se face cu succes, se apeleaza functia callback din app(handle_connect_success)
                if hasattr(self, 'on_login'):
                    self.on_login(self.get_login_data())
        else:
            messageBoxes.show_warning_messagebox("Toate campurile trebuie completate corect")
            self.clientID.clear()
            self.username.clear()
            self.password.clear()
            self.lastWill.clear()
            self.brokerAddress.clear()
            self.cleanSessionCheckBox.setChecked(False)
            self.willRetainCheckBox.setChecked(False)

    """functie ce returneaza datele primite la login"""
    def get_login_data(self):
        return {
            'username': self.username.text(),
            'clean_session': self.cleanSessionCheckBox.isChecked(),
            'mqtt': self.mqtt
        }

    def closeEvent(self, event):
        self.close_event.set()
        event.accept()