import sys
from PyQt5.QtWidgets import QApplication
from init import LoginWindow
from mainWindow import MainWindow


class App:
    def __init__(self):
        self.login_window = None
        self.main_window = None

    def show_login(self):
        self.login_window = LoginWindow()
        # Setează funcția callback
        self.login_window.on_login_success = self.handle_login
        self.login_window.show()

    def handle_login(self):

        # Ascunde fereastra de login
        self.login_window.hide()

        # Creează și arată fereastra principală
        self.main_window = MainWindow()
        self.main_window.show()




