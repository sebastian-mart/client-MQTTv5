import multiprocessing.queues
import sys

from PyQt5.QtWidgets import QWidget, QLineEdit, QPushButton, QVBoxLayout, QLabel, QCheckBox, QApplication
import messageBoxes
import logging
from mqtt import MQTT
import re

logger = logging.getLogger(__name__)

def run(login_info : multiprocessing.queues.Queue):
    app = QApplication(sys.argv)

    class LoginWindow(QWidget):
        def __init__(self, login_info : multiprocessing.queues.Queue):
            super().__init__()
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

            self.cleanSessionCheckBox = QCheckBox("Clean Session", self)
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

            self.login_info = login_info

        """Aici se va face apelul la functia de conectare la server MQTT"""

        def connect(self):
            if self.brokerAddress.text() and self.password.text() and self.lastWill.text() and self.username.text():

                # TODO logica conectare mqtt

                logger.debug("Introducere date")
                self.login_info.put_nowait(self.get_login_data())
                self.close()
                # daca,conectarea se face cu succes, se apeleaza functia callback din app(handle_connect_success)
            else:
                messageBoxes.show_warning_messagebox("Toate campurile trebuie completate")
                self.username.clear()
                self.password.clear()
                self.lastWill.clear()
                self.brokerAddress.clear()
                self.cleanSessionCheckBox.setChecked(False)
                self.willRetainCheckBox.setChecked(False)

        """functie ce returneaza datele primite la login"""

        def get_login_data(self):
            return {
                'broker': self.brokerAddress.text(),
                'clientID': self.clientID.text(),
                'username': self.username.text(),
                'password': self.password.text(),
                'last_will': self.lastWill.text(),
                'clean_session': self.cleanSessionCheckBox.isChecked(),
                'will_retain': self.willRetainCheckBox.isChecked()
            }

    aplication = LoginWindow(login_info)
    aplication.show()
    sys.exit(app.exec_())
