import socket
import logging

import messageBoxes

logger = logging.getLogger(__name__)

class Tcp:
    def __init__(self,host:str):
        self.host:str = socket.gethostbyname(host)
        self.port = 1883
        self.s_client =None

    def connect(self):
        try:
            ip = socket.gethostbyname(self.host)
        except:
            logger.critical("Nu exista host:"+str(self.host))
            messageBoxes.show_critical_messagebox("Nu Exista acest host!")
            return 1
        else:
            try:
                logger.debug("incearca sa se conecteze la adresa")
                self.s_client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self.s_client.settimeout(1)
                self.s_client.connect((ip, self.port))
            except:
                logger.critical("Nu se poate face conexiunea la port!")
                messageBoxes.show_critical_messagebox("Nu se poate face conexiunea la port!")
                self.close()
                return 1
        self.s_client.settimeout(None)
        return 0

    def send(self,data:bytes):
        try:
            self.s_client.send(data)
        except socket.error as e:
            raise ConnectionError('Exceptie la send' + str(e))

    def recv(self,size:int):
        try:
            return self.s_client.recv(size)
        except socket.error as e:
            raise ConnectionError('Exceptie la recv' + str(e))

    def close(self):
        self.s_client.close()