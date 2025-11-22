import time
from collections import namedtuple

import messageBoxes
import pachet
from tcp import Tcp
from pachet import decode_variable_byte_integer, Pachet
import property
import multiprocessing




class MQTT:
    def __init__(self,host:str,clientID:str,close_event):
        self.clientID = clientID
        self.tcp = Tcp(host)
        self.current_packet_bytes:bytes = None
        self.current_packet_len = None
        self.packets :pachet= []
        self.close_event=close_event

    def listen(self):
        data:bytes=self.tcp.recv(1024)
        bytes_left=len(data)
        if self.current_packet_bytes is not None:#daca mai e un pachet ce nu a fost completat din rcv-ul trecut
            if self.current_packet_len > bytes_left - 2 + len(self.current_packet_bytes):#verific daca lungimea pachetului mqtt e mai mare decat cea a datelor venite
                self.current_packet_bytes += data
                bytes_left = 0
            else:
                size_snippet_from_tcp = self.current_packet_len+2-len(self.current_packet_bytes)
                self.current_packet_bytes += data[:size_snippet_from_tcp]
                data = data.removeprefix(data[:size_snippet_from_tcp])
                bytes_left = len(data)
                print(self.current_packet_bytes)
                self.packets.append(pachet.decode_pachet(self.current_packet_bytes))
                self.current_packet_len = None
                self.current_packet_bytes = None
        while bytes_left>0:
            self.current_packet_len = decode_variable_byte_integer(data[1:])
            if self.current_packet_len > bytes_left - 2:
                self.current_packet_bytes = data
                bytes_left = 0
            else:
                self.current_packet_bytes = data[:self.current_packet_len + 2]
                data = data.removeprefix(data[:self.current_packet_len+2])
                bytes_left = len(data)
                print(self.current_packet_bytes)
                self.packets.append(pachet.decode_pachet(self.current_packet_bytes))
                self.current_packet_len = None
                self.current_packet_bytes = None

    def listenParallel(self):
        while True:
            self.listen()
            if self.close_event.is_set():
                return

    def close(self):
        self.tcp.close()

    def run(self):
        # self.connect()
        # self.listen()
        # if self.packets[0].Return_Code != 0:
        #     self.close()
        listen_proces = multiprocessing.Process(target=self.listenParallel)
        ping_proces = multiprocessing.Process(target=self.pingParallel)
        listen_proces.start()
        ping_proces.start()
        listen_proces.join()
        ping_proces.join()
        self.close()



    def connect(self,username:str,password:str,lastWill:str,willRetain:bool,cleanSession:bool):
        err = self.tcp.connect()
        if err:
            return 1
        p = pachet.Pachet(tip='CONNECT', QoS=1, Retain=willRetain, Session_Clean_Present=cleanSession, Keep_Alive=10, ClientID=self.clientID,
                   Username=username, Password=password, Topic='Will/'+username, Message=lastWill)
        prop = dict()
        prop['Session Expiry Interval'] = 10
        prop['Receive Maximum'] = 10
        prop['Maximum Packet Size'] = 6000
        prop['Will Delay Interval'] = 200
        p.Property = prop
        b = pachet.encode_pachet(p)
        self.tcp.send(b)
        return 0

    def connect_ext(self,username:str,password:str,lastWill:str,willRetain:bool,cleanSession:bool):
        err = self.connect(username,password,lastWill,willRetain,cleanSession)
        if err:
            return 1
        # listen_proc=multiprocessing.Process(target=self.listen)
        # listen_proc.start()
        # time.sleep(2)
        self.listen()
        if not self.packets or self.packets[0].Return_Code != 0 :
            print(self.packets[0].Return_Code)
            messageBoxes.show_critical_messagebox("Conectare esuata!")
            self.close()
            return 1
        return 0

    def disconnect(self):
        pass

    def publish(self, topic, payload):
        pass

    def subscribe(self, topic):
        pass

    def unsubscribe(self, topic):
        pass

    def puback(self, topic):
        pass

    def pubrec(self, topic, payload):
        pass

    def pubrel(self, topic, payload):
        pass

    def pubcomp(self, topic, payload):
        pass

    def pingParallel(self):
        while True:
            time.sleep(5)
            self.ping()
            if self.close_event.is_set():
                return

    def ping(self):
        pingreq = pachet.encode_pachet(Pachet(tip='PINGREQ'))
        self.tcp.send(pingreq)