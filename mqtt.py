import time
from collections import namedtuple


from pachet import encode_pachet, Pachet
from sesiune import sesiune
from CustomExceptions import NoCONNACKError, MQTTError
from tcp import Tcp
from pachet import decode_variable_byte_integer, Pachet, decode_pachet
import logging
import multiprocessing



logger = logging.getLogger(__name__)

class MQTT:
    def __init__(self,host:str,clientID:str,close_event,close_lock : multiprocessing.Lock):
        self.sesiune = None
        self.clientID = clientID
        self.tcp = Tcp(host)
        self.current_packet_bytes:bytes = None
        self.current_packet_len = None
        self.close_event=close_event
        self.PachetCONNACK = None
        self.PachetCONNECT = None
        self.que_to_app = multiprocessing.Queue(10)
        self.que_to_sesiune = multiprocessing.Queue(10)
        self.close_lock : multiprocessing.Lock = close_lock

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
                #print(self.current_packet_bytes)
                pachet = decode_pachet(self.current_packet_bytes)
                if pachet.tip == 'CONNACK':
                    self.PachetCONNACK = pachet
                else:
                    multiprocessing.Process(target=self.processing_packets, args=(pachet,)).start()
                self.current_packet_len = None
                self.current_packet_bytes = None

    def listenParallel(self):
        while True:
            try:
                self.listen()
            except MQTTError as e:
                logger.info("Programul s-a inchis ca urmare a unei exceptii in listenParallel" + str(e.args[0]))
                self.close_lock.release()

    def close(self):
        self.tcp.close()
    "Lansarea proceselor paralele si asteptarea inchiderii aplicatiei"
    def run(self):
        logger.debug('Lansare procese mqtt')
        listen_proces = multiprocessing.Process(target=self.listenParallel)
        ping_proces = multiprocessing.Process(target=self.pingParallel)
        sesine_proces = multiprocessing.Process(target=self.sesiuneaParalel)

        listen_proces.start()
        ping_proces.start()
        sesine_proces.start()

        self.close_lock.acquire()
        logger.debug('Oprire program')
        "Se notifica GUI-ul ca aplicatia trebuie sa se ichida"
        if not self.close_event.is_set:
            self.close_event.set()
        try:
            disconect = Pachet(tip = 'DISCONNECT', Return_Code=0)
            self.sendPachet(disconect)
        except :
            pass
        listen_proces.kill()
        ping_proces.kill()
        sesine_proces.kill()


        listen_proces.join()
        ping_proces.join()
        sesine_proces.join()

        self.close()

    def processing_packets(self,pachet : Pachet):
        print('Din procesare ' + pachet.tip)
        self.que_to_app.put('Primit ' + pachet.tip)
        if pachet.tip == 'SUBACK':
            self.que_to_sesiune.put(('primt',pachet))
        if pachet.tip == 'PUBLISH':
            logger.debug(pachet.Message)
            self.que_to_app.put(pachet.Message)

    def connect(self,connectPachet : Pachet):
        self.tcp.connect()
        b = encode_pachet(connectPachet)
        self.tcp.send(b)
        pass

    def disconnect(self):
        pass

    def publish(self, topic, payload, qos,retain):
        pachetPUBLISH=Pachet(tip='PUBLISH')
        pachetPUBLISH.Topic = topic
        pachetPUBLISH.QoS = int(qos)
        pachetPUBLISH.Message = payload
        pachetPUBLISH.Retain = retain
        pachetPUBLISH.dup = False
        if pachetPUBLISH.QoS > 0:
            self.que_to_sesiune.put(('trimite',pachetPUBLISH))
        else:
            pachetPUBLISH.PachetID = 0
            self.que_to_sesiune.put(('trimite',pachetPUBLISH))


    def subscribe(self, topic, qos = 2):
        pachetSUB = Pachet(tip = 'SUBSCRIBE')
        pachetSUB.Topic = topic
        pachetSUB.QoS = qos
        self.que_to_sesiune.put(('trimite',pachetSUB))



    def pingParallel(self):
        while True:
            time.sleep(self.sesiune.Keep_Alive * 0.95)
            try:
                self.ping()
            except MQTTError as e:
                logger.info("Programul s-a inchis ca urmare a unei exceptii in pingParallel" + str(e.args[0]))
                self.close_lock.release()


    def sesiuneaParalel(self):
        while True:
            msg = self.que_to_sesiune.get()
            if msg[0] == 'trimite':
                p : Pachet = msg[1]
                if p.tip == 'SUBSCRIBE':
                    p.PachetID = self.sesiune.getPachetID()
                    p.QoS = min(self.sesiune.MaxQoS, p.QoS)
                    self.sendPachet(p)
                elif p.QoS == 0:
                    logger.debug(p.Topic + ' ' + p.Message)
                    self.sendPachet(p)
                elif p.QoS == 1:
                    self.sesiune.sndQoS1(p)


            if msg[0] == 'primit':
                p : Pachet = msg[1]
                if p.tip == 'SUBACK':
                    self.sesiune.removePachetID(p)
                elif p.QoS == 'PUBACK':
                    self.sesiune.rcvQoS1(p)




    def ping(self):
        pingreq = encode_pachet(Pachet(tip='PINGREQ'))
        self.tcp.send(pingreq)

    def sendPachet(self,pachet : Pachet):
        byte_pachet = encode_pachet(pachet)
        self.tcp.send(byte_pachet)

    "Metoda apelata de procesul principal, asigura conectarea cu brokerul sau ridica o exceptie in caz contrar"
    def connect_to_broker(self):
        logger.debug('Se initiaza sesiune')
        self.sesiune = sesiune(self.PachetCONNECT,self.sendPachet)
        self.connect(self.PachetCONNECT)
        try:
            while self.PachetCONNACK == None:
                self.listen()
        except ConnectionError as e:
            raise NoCONNACKError(e.args)
        logger.debug('Se valideaza pachetul CONNACK')
        self.sesiune.checkCONNACK(self.PachetCONNACK)
