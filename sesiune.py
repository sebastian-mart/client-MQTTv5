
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
        self.incompleteQoS1 : dict[int,multiprocessing.Process] = dict()
        #Exista doua tipuri de handshake-uri QoS = 2, pe care le incepi si pe care le incepe serverul, astfel PachetID-urile pot coincide si handshake-urile care neterminate trebuie tinute in 2 colectii pentru a fi gestionate corect
        self.incompleteQoS2snd = dict()   #colectia de handshake-uri incepute de client
        self.incompleteQoS2rcv = dict()   #colectia de handshake-uri incepute de server
        self.curentQoSConv = 0
        self.PacketID = list()
        self.lock = multiprocessing.Lock()
        self.MaxQoS = None
        if pachet.tip is None or pachet.tip != 'CONNECT':
            raise SesionError('Pachetul primit nu este CONNECT')
        self.ClientID = pachet.ClientID
        self.MaximumPachetSize = pachet.Property.get('Maximum Packet Size')
        self.MaxQoSConv = pachet.Property.get('Receive Maximum')
        self.Keep_Alive = pachet.Keep_Alive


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
        #self.lock.acquire()
        timer = multiprocessing.Process(target=self.resendQoS1,args=(pachet,))
        self.incompleteQoS1[pachet.PachetID] = timer
        self.incompleteQoS1[pachet.PachetID].start()
        self.send(pachet)
        #self.lock.release()

    #Metoda care gestioneaza primirea unui PUBACK
    def rcvQoS1(self,pachet : Pachet):
        logger.info('Se obitine lock pentru rcvQoS1')
        self.lock.acquire()
        logger.info('S-a obtinut lock pentru rcvQoS1')
        self.incompleteQoS1.get(pachet.PachetID).terminate()
        self.incompleteQoS1.get(pachet.PachetID).join()
        self.incompleteQoS1.get(pachet.PachetID).close()
        self.incompleteQoS1.pop(pachet.PachetID)
        self.PacketID.remove(pachet.PachetID)
        logger.info('Procesul timer a fost oprit')
        self.lock.release()
        logger.info('lock relese in rcvQoS1')

    def resendQoS1(self,publish : Pachet):
        while True:
            time.sleep(60*10)   #10 minute
            publish.dup = True
            self.send(publish)
            logger.debug('S-a retrimis pachetul ' + str(publish.PachetID) + ' topic:' + publish.Topic +  ' mesaj: ' + publish.Message)

    #metoda care se ocupa de trmiterea pub-urilor cu qos = 2
    def sndQoS2(self, pachet : Pachet):
        pachet.PachetID = self.getPachetID()
        self.incompleteQoS2snd[pachet.PachetID] = pachet
        self.send(pachet)

    #metoda care se ocupa de finalizarea 'conversatiilor' de qos 2
    def rcvQoS2(self,pachet : Pachet):
        if pachet.tip == 'PUBLISH':                         #handshake inceput de server
            pachetPUBREC = Pachet(tip='PUBREC',Return_Code=0)
            pachetPUBREC.PachetID = pachet.PachetID
            self.incompleteQoS2rcv[pachet.PachetID] = pachetPUBREC
            self.send(pachetPUBREC)


        elif pachet.tip == 'PUBREC':                        #handshake inceput de client
            if not (self.incompleteQoS2snd[pachet.PachetID].tip == 'PUBLISH'):
                raise SesionError('PUBREC nu corespunde unui PUBLISH')
            pachetPUBREL = Pachet(tip='PUBREL', Return_Code=0)
            pachetPUBREL.PachetID=pachet.PachetID
            self.incompleteQoS2snd[pachet.PachetID] = pachetPUBREL
            self.send(pachetPUBREL)


        elif pachet.tip == 'PUBREL':                         #handshake inceput de server
            if not (self.incompleteQoS2rcv[pachet.PachetID].tip == 'PUBREC'):
                raise SesionError('PUBREL nu corespunde unui PUBREC')
            self.incompleteQoS2rcv.pop(pachet.PachetID)
            pachetPUBCOMP = Pachet(tip='PUBCOMP', Return_Code=0)
            pachetPUBCOMP.PachetID=pachet.PachetID
            self.send(pachetPUBCOMP)


        elif pachet.tip == 'PUBCOMP':                        #handshake inceput de client
            if not (self.incompleteQoS2snd[pachet.PachetID].tip == 'PUBREL'):
                raise SesionError('PUBCOMP nu corespunde unui PUBREL')
            self.incompleteQoS2snd.pop(pachet.PachetID)
            self.PacketID.remove(pachet.PachetID)