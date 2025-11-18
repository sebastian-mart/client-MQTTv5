import socket


class Tcp:
    def __init__(self,host:str):
        self.host:str = socket.gethostbyname(host)
        self.port = 1883
        self.s_client =None

    def connect(self):
        self.s_client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.s_client.connect((self.host, self.port))

    def send(self,data:bytes):
        self.s_client.send(data)

    def recv(self,size:int):
        return self.s_client.recv(size)

    def close(self):
        self.s_client.close()