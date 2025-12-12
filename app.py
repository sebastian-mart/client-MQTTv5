import multiprocessing

from PyQt5.QtCore import QTimer
from PyQt5.QtWidgets import QApplication
import sys
from mainWindow import MainWindow
import logging

from mqtt import MQTT

logger = logging.getLogger(__name__)

"""run():functia ce porneste rularea programului"""


def run(close_event, mqtt_coection : MQTT):
    app = QApplication(sys.argv)

    class App:
        def __init__(self):
            self.main_window = None

            self.close_event:multiprocessing.Event = close_event  #flag ce verifica daca programul trebuie inchis
            self.check_timer = QTimer()  #timer ce va rula functia de verificare a flag-ului la fiecare 200 ms
            self.check_timer.timeout.connect(self.check_event)
            self.check_timer.start(10)

            self.queue_timer = QTimer()  #timer pentru a verifca coada
            self.queue_timer.timeout.connect(self.check_queue)
            self.queue_timer.start(5)

            self.mqtt_concection = mqtt_coection
            self.username = mqtt_coection.PachetCONNECT.Username
            self.main_window = MainWindow(close_event, mqtt_coection)  # creeaza si arata fereastra principala
            self.main_window.show()


        """App.run():Firul principal al programului"""

        def run(self):
            if self.close_event.is_set():
                self.handle_close(
                    1)  #TODO ar trebui implementat si un exit_code pentru a anunta utilizatorul motivul inchiderii(daca e crash)


        def check_queue(self):
            while not mqtt_coection.que_to_app.empty():
                msg = mqtt_coection.que_to_app.get()
                self.main_window.output.appendPlainText(msg)
                print(msg)

        """Functie ce se ocupa de inchiderea programului"""

        def handle_close(self, exit_flag):
            if exit_flag == 1:
                logger.info("Iesire normala din aplicatie")
            #TODO alte coduri pentru iesire

            if self.main_window:
                self.main_window.close()

            "Oprirea modulului mqtt"
            if self.mqtt_concection:
                self.mqtt_concection.close_lock.release()


        """Functie ce verifica daca flagul de inchidere e setat"""

        def check_event(self):
            if self.close_event.is_set():
                self.handle_close(1)

    application = App()
    application.run()
    sys.exit(app.exec_())
