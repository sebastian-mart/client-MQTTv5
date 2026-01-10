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


def run(close_event,lock):
    app = QApplication(sys.argv)

    class App:
        def __init__(self):

            self.exit_flag :int= 0
            self.username = None
            self.login_window = None
            self.main_window = None
            self.user_info :dict= None
            self.mqtt_connection :MQTT= None #obiectul mqtt
            self.close_lock:multiprocessing.Lock =lock #lock-ul pentru inchidere program


            self.close_event: multiprocessing.Event = close_event  # flag ce verifica daca programul trebuie inchis
            self.check_timer = QTimer()  # timer ce va rula functia de verificare a flag-ului la fiecare 200 ms
            self.check_timer.timeout.connect(self.check_event)
            self.check_timer.start(10)

            self.queue_timer = QTimer()  # timer pentru a verifca coada
            self.queue_timer.timeout.connect(self.check_queue)


        """App.run():Firul principal al programului"""
        def run(self):
            self.show_login()
            if self.close_event.is_set():
                self.handle_close(
                    1)  #TODO ar trebui implementat si un exit_code pentru a anunta utilizatorul motivul inchiderii(daca e crash)

        """Se ocupa de afisarea primei ferestre de login"""
        def show_login(self):
            self.login_window = LoginWindow(close_event,self.close_lock)
            # Seteaza functia callback
            self.login_window.on_login = self.handle_connect_success
            self.login_window.show()

        """Functie rulata daca, clientul se conecteaza cu succes la broker"""

        def handle_connect_success(self, user_info):
            self.login_window.hide()  # ascunde fereastra de login
            self.user_info = user_info
            self.mqtt_connection=user_info['mqtt']
            # self.mqtt_connection.set_flag=self.handle_set_flag
            self.username=user_info['username']
            self.main_window = MainWindow(close_event,self.mqtt_connection,self.username)  # creeaza si arata fereastra principala
            self.main_window.show()
            self.queue_timer.start(5) #porneste timer pt q de date ce vin spre mainwindow
            self.proces_mqtt = multiprocessing.Process(target=self.mqtt_connection.run)
            self.proces_mqtt.start()


        def check_queue(self):
            while not self.mqtt_connection.que_to_app.empty():
                msg = self.mqtt_connection.que_to_app.get()
                self.main_window.output.appendPlainText(msg)
                print(msg)



        """Functie ce se ocupa de inchiderea programului"""
        def handle_close(self, exit_flag):

            logger.info("Iesire normala din aplicatie")
            # TODO alte coduri pentru iesire

            if self.main_window:
                self.main_window.close()

            if self.login_window:
                self.login_window.close()

            "Oprirea modulului mqtt"
            if self.mqtt_connection:
                logger.debug("SUNT IN HANDLE_CLOSE SI APELEZ self.mqtt_connection.close_lock.release()")
                self.mqtt_connection.close_lock.release()


        """Functie ce verifica daca flagul de inchidere e setat"""
        def check_event(self):
            if self.close_event.is_set():
                logger.debug("S-a setat close_event")
                self.handle_close(1)

    application = App()
    application.run()
    sys.exit(app.exec_())
