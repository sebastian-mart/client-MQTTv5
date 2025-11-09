from PyQt5.QtWidgets import QWidget, QLineEdit, QPushButton, QVBoxLayout, QLabel, QCheckBox


class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Login")
        self.setGeometry(800, 300, 400, 200)
        self.setStyleSheet("background-color: gray")
        # self.setStyleSheet("background-color: gray;color: solid black;border:1px solid white;")

        self.brokerAddress = QLineEdit(self)
        self.brokerAddress.setPlaceholderText("Broker Address")
        self.brokerAddress.setStyleSheet("background-color: white")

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
        self.lastWill.returnPressed.connect(self.check_login)

        self.cleanSessionCheckBox= QCheckBox("Clean Session",self)
        self.cleanSessionCheckBox.setChecked(False)

        self.button = QPushButton("Login")
        self.button.clicked.connect(self.check_login)



        layout = QVBoxLayout()
        layout.addWidget(QLabel("Enter credentials"))
        layout.addWidget(self.brokerAddress)
        layout.addWidget(self.username)
        layout.addWidget(self.password)
        layout.addWidget(self.lastWill)
        layout.addWidget(self.cleanSessionCheckBox)
        layout.addWidget(self.button)


        self.setLayout(layout)

    def check_login(self):
        if self.brokerAddress.text() and self.password.text() and self.lastWill.text() and self.username.text():
            # apeleaza functia callback din app(handle_login)
            if hasattr(self, 'on_login_success'):
                self.on_login_success()
        else:
            self.username.clear()
            self.password.clear()
            self.lastWill.clear()
            self.broerAdkdress.clear()

    ##functie ce returneaza datele primite la login
    def get_login_data(self):
        return {
            'broker': self.brokerAddress.text(),
            'username': self.username.text(),
            'password': self.password.text(),
            'last_will': self.lastWill.text(),
            'clean_session': self.cleanSessionCheckBox.isChecked()
        }