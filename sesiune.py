
import logging
import time
from multiprocessing.managers import SyncManager
from typing import Dict

from pachet import Pachet
from CustomExceptions import SesionError
import multiprocessing
logger = logging.getLogger(__name__)

class sesiune:
    def __init__(self,pachet : Pachet, send):
        self.send = send
        self.incompleteQoS1 = dict()
        self.incompleteQoS2 = dict()
        self.curentQoSConv = 0
        self.PacketID = list()
        self.lock = multiprocessing.Lock()
        self.MaxQoS = None
        if pachet.tip is None or pachet.tip != 'CONNECT':
            raise SesionError('Pachetul primit nu este CONNECT')
        self.ClientID = pachet.ClientID
        self.MaximumPachetSize = pachet.Property.get('Maximum Packet Size')
        self.MaxQoSConv = pachet.Property.get('Recive Maximum')
        self.Keep_Alive = pachet.Keep_Alive
    def checkCONNACK(self, pachet : Pachet):
        if pachet.tip is None or pachet.tip != 'CONNACK':
            raise SesionError('Pachetul primit nu este CONNACK')
        logger.debug('Vericare return code connack')
        if pachet.Return_Code != 0:
            raise SesionError('CONNACK cu return code ' + str(pachet.Return_Code))


        logger.debug('Verificare Recive Maximum connack')
        maxRcv = pachet.Property.get('Recive Maximum')
        if maxRcv is not None:
            if maxRcv == 0:
                raise SesionError('Pachetul CONNACK contine un ')
            if self.MaxQoSConv < maxRcv:
                raise SesionError('Recive Maximum mai mare decat cel trimits')
            self.MaxQoSConv = maxRcv

        logger.debug('Verificare Maximum QoS')
        MaxQoS = pachet.Property.get('Maximum QoS')
        if MaxQoS is not None:
            self.MaxQoS = MaxQoS
        else:
            self.MaxQoS = 2

        logger.debug('Verifcare Maximum Packet Size')
        maxPachetSize = pachet.Property.get('Maximum Packet Size')
        if maxPachetSize < self.MaximumPachetSize:
            self.MaximumPachetSize  = maxPachetSize

        logger.debug('Server Keep Alive')
        serverKeepAlive = pachet.Property.get('Server Keep Alive')
        if serverKeepAlive is not None:
            self.Keep_Alive = serverKeepAlive
        self.curentQoSConv = 0



    def getPachetID(self) -> int:
        self.lock.acquire()
        i = int(1)
        while i in self.PacketID:
            i = i + 1
        self.PacketID.append(i)
        self.lock.release()
        return i
    def removePachetID(self, pachet : Pachet):
        self.lock.acquire()
        self.PacketID.remove(pachet.PachetID)
        self.lock.release()

    #Metoda care gestioneaza trimiterea unui PUBLISH cu QoS = 1
    def sndQoS1(self, pachet : Pachet):
        pachet.PachetID = self.getPachetID()
        logger.debug('Se obitine lock pentru sndQoS1')
        self.lock.acquire()
        logger.debug('S-a obtinut lock pentru sndQoS1')
        self.send(pachet)
        pachet.dup = True
        timer = multiprocessing.Process(target=self.resendQoS1,args=(pachet,))
        self.incompleteQoS1[pachet.PachetID] = timer
        self.lock.release()
        logger.debug('lock relese in sndQoS1')

    #Metoda care gestioneaza primirea unui PUBACK
    def rcvQoS1(self,pachet : Pachet):
        logger.debug('Se obitine lock pentru rcvQoS1')
        self.lock.acquire()
        logger.debug('S-a obtinut lock pentru rcvQoS1')
        self.incompleteQoS1.get(pachet.PachetID).kill()
        self.incompleteQoS1.get(pachet.PachetID).join()
        self.incompleteQoS1.get(pachet.PachetID).close()
        self.incompleteQoS1.pop(pachet.PachetID)
        self.PacketID.remove(pachet.PachetID)
        logger.debug('Procesul timer a fost oprit')
        self.lock.release()
        logger.debug('lock relese in rcvQoS1')

    def resendQoS1(self,publish : Pachet):
        while True:
            time.sleep(60*10)   #10 minute
            self.send(publish)
            logger.debug('S-a retrimis pachetul ' + str(publish.PachetID) + ' topic:' + publish.Topic +  ' mesaj: ' + publish.Message)