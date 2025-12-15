import socket
import logging
from asyncio import timeout

import messageBoxes

logger = logging.getLogger(__name__)

class Tcp:
    def __init__(self,host:str,timeout:int):
        self.host:str = host
        self.port = 1883
        self.s_client =None
        self.timeout=timeout

    def connect(self):
        try:
            ip = socket.gethostbyname(self.host)
        except:
            logger.critical("Nu exista host sau lipsa internet:"+str(ip))
            # messageBoxes.show_critical_messagebox("Nu Exista acest host sau lipsa internet!")
            return 1
        else:
            try:
                logger.debug("incearca sa se conecteze la adresa")
                self.s_client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self.s_client.settimeout(2)
                self.s_client.connect((ip, self.port))
            except socket.error as e:
                logger.critical("Nu se poate face conexiunea la port!")
                # messageBoxes.show_critical_messagebox("Nu se poate face conexiunea la port!")
                self.close()
                return 1
        self.s_client.settimeout(self.timeout * 2)
        return 0

    def send(self,data:bytes):
        if self.s_client is None:
            # messageBoxes.show_critical_messagebox("Conexiune Pierduta cu serverul")
            raise ConnectionError("Socket-ul nu este conectat (None).")
        try:
            self.s_client.send(data)
            logger.debug("din tcp send mesaj " + str(data))
        except socket.error as e:
            raise ConnectionError('Exceptie la send' + str(e))

    def recv(self,size:int):
        try:
            data = self.s_client.recv(size)
            return data
        except socket.error as e:
            # messageBoxes.show_critical_messagebox("Conexiune Pierduta")
            raise ConnectionError('Exceptie la recv' + str(e))
        except Exception as ex:
            # messageBoxes.show_critical_messagebox("Conexiune Pierduta")
            raise ConnectionError('Exceptie neidentificats la recv' + str(ex))

    def close(self):
        self.s_client.close()