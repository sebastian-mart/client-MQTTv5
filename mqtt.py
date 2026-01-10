import time
from collections import namedtuple

import messageBoxes
from pachet import encode_pachet, Pachet
from sesiune import sesiune
from CustomExceptions import NoCONNACKError, MQTTError, SesionError
from tcp import Tcp
from pachet import decode_variable_byte_integer, Pachet, decode_pachet
import logging
import multiprocessing



logger = logging.getLogger(__name__)

class MQTT:
    def __init__(self,host:str,clientID:str,close_event,close_lock : multiprocessing.Lock):
        self.sesiune = None
        self.clientID = clientID
        self.tcp = Tcp(host,10)
        self.current_packet_bytes:bytes = None
        self.current_packet_len = None
        self.close_event=close_event
        self.PachetCONNACK = None
        self.PachetCONNECT = None
        self.que_to_app = multiprocessing.Queue(10)
        self.que_to_sesiune = multiprocessing.Queue(10)
        self.close_lock : multiprocessing.Lock = close_lock

    def listen(self):
        try:
            data:bytes=self.tcp.recv(1024)
            if len(data) == 0:
                raise ConnectionError("Serverul a inchis conexiunea (0 bytes received)")
            logger.debug("mesaj primit data:"+str(data))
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
        except ConnectionError as c:
            logger.debug("Eroare la receieve tcp"+str(c))
            raise c
        except Exception as e:
            logger.debug("Eroare despartire mesaje in listen" + str(e))
            raise e


    def listenParallel(self):
        while True:
            try:
                self.listen()
            except MQTTError as m:
                logger.info("Programul s-a inchis ca urmare a unei exceptii mqtt in listenParallel" + str(m.args[0]))
                self.close_lock.release()
            except Exception as e:
                logger.info("Programul s-a inchis ca urmare a unei exceptii in listenParallel" + str(e.args[0]))
                self.close_lock.release()

    def close(self):
        if self.tcp.s_client is not None:
            self.tcp.close()
        
    "Lansarea proceselor paralele si asteptarea inchiderii aplicatiei"
    def run(self):
        logger.debug('Lansare procese mqtt')
        listen_proces = multiprocessing.Process(target=self.listenParallel)
        ping_proces = multiprocessing.Process(target=self.pingParallel)
        session_proces = multiprocessing.Process(target=self.sesiuneaParalel)

        listen_proces.start()
        ping_proces.start()
        session_proces.start()

        self.close_lock.acquire()
        logger.debug('Oprire program')
        "Se notifica GUI-ul ca aplicatia trebuie sa se ichida"
        if not self.close_event.is_set():
            self.close_event.set()
        try:
            disconect = Pachet(tip='DISCONNECT', Return_Code=0)
            self.sendPachet(disconect)
        except :
            pass
        finally:
            listen_proces.terminate()
            ping_proces.terminate()
            session_proces.terminate()


            listen_proces.join()
            ping_proces.join()
            session_proces.join()

            self.close()

    def processing_packets(self,pachet : Pachet):
        print('Din procesare ' + pachet.tip)
        if pachet.tip == 'SUBACK':
            self.que_to_sesiune.put(('primit',pachet))
        if pachet.tip == 'PUBLISH':
            logger.debug(pachet.Message)
            self.que_to_app.put(pachet.Message)
            if pachet.QoS == 1:
                pachetPUBACK = Pachet(tip='PUBACK')
                pachetPUBACK.PachetID = pachet.PachetID
                pachetPUBACK.Return_Code = 0
                self.sendPachet(pachetPUBACK)
            if pachet.QoS == 2:
                self.que_to_sesiune.put(('primit',pachet))
        if pachet.tip == 'PUBACK' or pachet.tip == 'PUBREC' or pachet.tip == 'PUBREL' or pachet.tip == 'PUBCOMP':
            self.que_to_sesiune.put(('primit',pachet))


    def connect(self,connectPachet : Pachet):
        res = self.tcp.connect()
        if res !=0:
            raise ConnectionError("Nu s-a putut stabili conexiunea TCP")
        try:
            b = encode_pachet(connectPachet)
            self.tcp.send(b)
        except Exception as e:
            self.close_lock.release()
            logger.critical("Eroare la conectare tcp in mqtt.connect")
            self.close_event.set()
            raise e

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
            time.sleep(self.sesiune.Keep_Alive * 0.85)
            try:
                self.ping()
            except MQTTError as m:
                logger.critical("Programul s-a inchis ca urmare a unei exceptii in pingParallel" + str(m.args[0]))
                self.close_lock.release()
                return
            except Exception as e:
                logger.critical("Eroare ping (ce nu tine de aplicatie), inchidere program"+str(e))
                self.close_lock.release()
                return



    def sesiuneaParalel(self):
        while True:
            try:
                msg = self.que_to_sesiune.get()
                if msg[0] == 'trimite':
                    p: Pachet = msg[1]
                    if p.tip == 'SUBSCRIBE':
                        p.PachetID = self.sesiune.getPachetID()
                        p.QoS = min(self.sesiune.MaxQoS, p.QoS)
                        self.sendPachet(p)
                    elif p.QoS == 0:
                        logger.debug(p.Topic + ' ' + p.Message)
                        self.sendPachet(p)
                    elif p.QoS == 1:
                        self.sesiune.sndQoS1(p)
                    elif p.QoS == 2:
                        self.sesiune.sndQoS2(p)

                if msg[0] == 'primit':
                    p: Pachet = msg[1]
                    logger.debug('Primit')
                    if p.tip == 'SUBACK':
                        self.sesiune.removePachetID(p)
                    elif p.tip == 'PUBACK':
                        self.sesiune.rcvQoS1(p)
                    # Numai PUBLISH-uri cu qos 2 sunt trimise acestui proces
                    elif p.tip == 'PUBLISH' or p.tip == 'PUBREC' or p.tip == 'PUBREL' or p.tip == 'PUBCOMP':
                        self.sesiune.rcvQoS2(p)
            except MQTTError as m:
                logger.critical("Programul s-a inchis ca urmare a unei exceptii in pingParallel" + str(m.args[0]))
                self.close_lock.release()
                return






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
        self.checkCONNACK(self.PachetCONNACK)


    def checkCONNACK(self, pachet : Pachet):
        if pachet.tip is None or pachet.tip != 'CONNACK':
            raise ConnectionError('Pachetul primit nu este CONNACK')
        logger.debug('Vericare return code connack')
        if pachet.Return_Code != 0:
            raise ConnectionError('CONNACK cu return code ' + str(pachet.Return_Code))
        logger.debug('Verificare Recive Maximum connack')
        maxRcv = pachet.Property.get('Receive Maximum')
        if maxRcv is not None:
            if maxRcv == 0:
                raise ConnectionError('Pachetul CONNACK contine un ')
            if self.sesiune.MaxQoSConv < maxRcv:
                raise ConnectionError('Receive Maximum mai mare decat cel trimits')
            self.sesiune.MaxQoSConv = maxRcv

        logger.debug('Verificare Maximum QoS')
        MaxQoS = pachet.Property.get('Maximum QoS')
        if MaxQoS is not None:
            self.sesiune.MaxQoS = MaxQoS
        else:
            self.sesiune.MaxQoS = 2

        logger.debug('Verifcare Maximum Packet Size')
        maxPachetSize = pachet.Property.get('Maximum Packet Size')
        if maxPachetSize < self.sesiune.MaximumPachetSize:
            self.sesiune.MaximumPachetSize  = maxPachetSize

        logger.debug('Server Keep Alive')
        serverKeepAlive = pachet.Property.get('Server Keep Alive')
        if serverKeepAlive is not None:
            self.sesiune.Keep_Alive = serverKeepAlive
        self.sesiune.curentQoSConv = 0


    def set_connect_packet(self,qos:int,retain:bool,session_clean_present:bool,keep_alive:int,ClientID:str,Username:str,password:str,topic:str,message:str):
        self.PachetCONNECT=Pachet(tip='CONNECT', QoS=qos, Retain=retain, Session_Clean_Present=session_clean_present, Keep_Alive=keep_alive,
                   ClientID=ClientID,
                   Username=Username, Password=password,
                   Topic='Will/' + Username, Message=message)
        prop = dict()
        prop['Session Expiry Interval'] = 10
        prop['Receive Maximum'] = 10
        prop['Maximum Packet Size'] = 6000
        prop['Will Delay Interval'] = 200
        self.PachetCONNECT.Property = prop

