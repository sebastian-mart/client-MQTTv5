from loginWindow import LoginWindow
from mainWindow import MainWindow
import logging

logger = logging.getLogger(__name__)

class App:
    def __init__(self):
        self.login_window = None
        self.main_window = None
        self.user_info = None

    """run():Firul principal al programului"""
    def run(self):
        self.show_login()


    """Se ocupa de afisarea primei ferestre de login"""
    def show_login(self):
        self.login_window = LoginWindow()
        # Setează funcția callback
        self.login_window.on_login = self.handle_connect_success
        self.login_window.show()

    """Functie rulata daca, clientul se conecteaza cu succes la broker"""
    def handle_connect_success(self,user_info):
        # Ascunde fereastra de login
        self.login_window.hide()
        self.user_info = user_info
        # Creează și arată fereastra principală
        self.main_window = MainWindow()
        self.main_window.show()

    """Functie ce se ocupa de inchiderea programului"""
    def handle_close(self,exit_flag):
        if exit_flag == 1:
            logger.info("Iesire normala din aplicatie")
        #TODO alte coduri pentru iesire



