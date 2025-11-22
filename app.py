import multiprocessing

from PyQt5.QtCore import QTimer
from PyQt5.QtWidgets import QApplication
import sys
from loginWindow import LoginWindow
from mainWindow import MainWindow
from mqtt import MQTT
import logging

logger = logging.getLogger(__name__)

"""run():functia ce porneste rularea programului"""


def run(close_event):
    app = QApplication(sys.argv)

    class App:
        def __init__(self):
            self.username = None
            self.login_window = None
            self.main_window = None
            self.user_info :dict= None
            self.mqtt:MQTT = None
            self.proces_mqtt:multiprocessing.Process = None

            self.close_event:multiprocessing.Event = close_event  #flag ce verifica daca programul trebuie inchis
            self.check_timer = QTimer()  #timer ce va rula functia de verificare a flag-ului la fiecare 200 ms
            self.check_timer.timeout.connect(self.check_event)
            self.check_timer.start(200)

        """App.run():Firul principal al programului"""

        def run(self):
            self.show_login()
            if self.close_event.is_set():
                self.handle_close(
                    1)  #TODO ar trebui implementat si un exit_code pentru a anunta utilizatorul motivul inchiderii(daca e crash)

        """Se ocupa de afisarea primei ferestre de login"""

        def show_login(self):
            self.login_window = LoginWindow(close_event)
            # Setează funcția callback
            self.login_window.on_login = self.handle_connect_success
            self.login_window.show()

        """Functie rulata daca, clientul se conecteaza cu succes la broker"""

        def handle_connect_success(self, user_info):
            logger.debug("a intrat in functia handle pt conectare cu succes")
            self.login_window.hide()  # ascunde fereastra de login
            self.user_info = user_info
            self.mqtt=user_info['mqtt']
            self.username=user_info['username']
            self.main_window = MainWindow(close_event)  # creeaza si arata fereastra principala
            self.main_window.show()
            self.proces_mqtt = multiprocessing.Process(target=self.mqtt.run)
            self.proces_mqtt.start()


        """Functie ce se ocupa de inchiderea programului"""

        def handle_close(self, exit_flag):
            if exit_flag == 1:
                logger.info("Iesire din aplicatie")
            #TODO alte coduri pentru iesire

            if self.main_window:
                self.main_window.close()
            if self.login_window:
                self.login_window.close()
            if self.mqtt:
                self.mqtt.close()
                self.proces_mqtt.close()

        """Functie ce verifica daca flagul de inchidere e setat"""

        def check_event(self):
            if self.close_event.is_set():
                self.handle_close(1)

    application = App()
    application.run()
    sys.exit(app.exec_())
