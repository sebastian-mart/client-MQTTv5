
from CustomExceptions import PachetError
from property import  propertyNameToBytes, decode_variable_byte_integer, encode_variable_byte_integer, encode_string, decode_propertyes

class Pachet:
    tip : str
    dup : bool
    QoS : int
    Retain : bool
    PachetID : int
    Session_Clean_Present : bool #Clean pentru CONNECT Presant pentru CONNACK
    Keep_Alive : int
    Return_Code : int
    ClientID : str
    Topic : str # Will Topic si Topic Name
    Message : str # si Will la CONNECT
    Username : str
    Password : str
    Property : dict
    def __init__(self,tip:str = None, dup:bool = None, QoS:int = None, Retain:bool = None, PachetID:int = None, \
                 Session_Clean_Present:bool = None, Keep_Alive:int = None, Return_Code:int = None , \
                 ClientID:str = None, Topic:str = None, Message:str = None, Username:str = None, Password:str = None, \
                 Property:dict = None):
        self.tip = tip
        self.dup = dup
        self.QoS = QoS
        self.Retain = Retain
        self.PachetID = PachetID
        self.Session_Clean_Present = Session_Clean_Present
        self.Keep_Alive = Keep_Alive
        self.Return_Code = Return_Code
        self.ClientID = ClientID
        self.Topic = Topic
        self.Message = Message
        self.Username = Username
        self.Password = Password
        self.Property = Property


def encodeCONNECT(pachet : Pachet) -> bytes:
    variable_header = len(b'MQTT').to_bytes(2, byteorder='big') + b'MQTT'
    variable_header += int(5).to_bytes(1, byteorder='big')  #Protolol level

    # flaguri username  password will retain will QoS will flag clean start reserved
    if pachet.Retain == None or pachet.QoS == None or pachet.Session_Clean_Present == None:
        raise PachetError("Un camp ditre will retain, will QoS sau clean start este None")
    if pachet.QoS > 2 or pachet.QoS < 0:
        raise PachetError("QoS nu este 0 1 sau 2")
    connect_flags = (1 << 7) | (1 << 6) | (int(pachet.Retain == True) << 5) | (pachet.QoS << 3) | (1 << 2) | (
                int(pachet.Session_Clean_Present == True) << 1) | 0
    variable_header += connect_flags.to_bytes()
    variable_header += pachet.Keep_Alive.to_bytes(2, byteorder='big')

    # Recive Maximum
    if pachet.Property.get('Receive Maximum') == None:
        raise PachetError('Proprietatea Receive Maximum lipseste')
    camp_prop = propertyNameToBytes('Receive Maximum')
    camp_prop += int(pachet.Property.get('Receive Maximum')).to_bytes(2, 'big')

    # Session Expiry Interval
    if pachet.Session_Clean_Present == False:
        if pachet.Property.get('Session Expiry Interval') == None:
            raise PachetError('Proprietatea Session Expiry Interval lipseste')
        camp_prop += propertyNameToBytes('Session Expiry Interval')
        camp_prop += int(pachet.Property.get("Session Expiry Interval")).to_bytes(4, byteorder='big')


    # Maximum Packet Size
    if pachet.Property.get('Maximum Packet Size') == None:
        raise PachetError('Proprietatea Maximum Packet Size lipseste')
    camp_prop += propertyNameToBytes('Maximum Packet Size')
    camp_prop += int(pachet.Property.get('Maximum Packet Size')).to_bytes(4, 'big')
    variable_header += encode_variable_byte_integer(len(camp_prop))
    variable_header += camp_prop

    payload = encode_string(pachet.ClientID)

    #Proprietati Will
    #Will Delay Interval
    if pachet.Property.get('Will Delay Interval') == None:
        raise PachetError('Proprietatea Will Delay Interval lipseste')
    will_prop = propertyNameToBytes('Will Delay Interval')
    will_prop += int(pachet.Property.get('Will Delay Interval')).to_bytes(4,'big')

    payload += encode_variable_byte_integer(len(will_prop))
    payload += will_prop
    if pachet.Topic == None:
        raise PachetError("Campul Topic este None")
    payload += encode_string(pachet.Topic)
    if pachet.Message == None:
        raise PachetError("Campul Message este None")
    payload += encode_string(pachet.Message)
    if pachet.Username == None:
        raise PachetError("Campul Usernmae este None")
    payload += encode_string(pachet.Username)
    if pachet.Password == None:
        raise PachetError("Campul Password este None")
    payload += encode_string(pachet.Password)

    #Construire fixed header si unire cu variable header si payload
    final = (1 << 4).to_bytes(1,'big')    #Tipul pachetului
    final += encode_variable_byte_integer(len(variable_header) + len(payload))
    final += (variable_header + payload)
    return final


def decodeCONNACK(byte_input : bytes) -> Pachet:
    pachet = Pachet()
    remanining_lenght = decode_variable_byte_integer(byte_input[1:])
    remanining = byte_input[1 + len(encode_variable_byte_integer(remanining_lenght)):]

    #Variable Header
    #Verficare connect flags
    if remanining[0] >> 1 != 0:
        raise PachetError("Bititi 7-1 din Connect Acknowledge Flags trebuie sa fie 0")
    pachet.Sesion_Clean_Present = (remanining[0] & 1 == 1)
    pachet.Return_Code = remanining[1]

    remanining = remanining[2:]
    len_prop = decode_variable_byte_integer(remanining)
    remanining = remanining[len(encode_variable_byte_integer(remanining_lenght)):]
    prop = decode_propertyes(remanining[0:len_prop],len_prop)
    pachet.Property.update(prop)
    remanining = remanining[len_prop:]
    if len(remanining) != 0:
        raise PachetError('Pachet primit formatat gresit')
    return pachet

def decode_pachet(byte_input : bytes) -> Pachet:
    tip = byte_input[1] >> 4
    if tip == 2: #CONNACK
        return decodeCONNACK(byte_input)
    raise PachetError("Tipul " + tip + "nu exista")

def encode_pachet(pachet : Pachet) -> bytes:
    if pachet.tip == None:
        raise PachetError("Tipul are valoarea None")
    if pachet.tip == 'CONNECT':
        return encodeCONNECT(pachet)
    raise PachetError("Tipul " + pachet.tip + " nu este corect")

if __name__ == '__main__':
        p = Pachet(tip = 'CONNECT', QoS = 1, Retain = False, Session_Clean_Present = False, Keep_Alive = 10, ClientID = "Ama", Username = "AnaU", Password = 'Maria', Topic = 'M', Message = 'MM')
        prop = dict()
        prop['Session Expiry Interval'] = 10
        prop['Receive Maximum'] = 10
        prop['Maximum Packet Size'] = 6000
        prop['Will Delay Interval'] = 200
        p.Property=prop
        b = encode_pachet(p)
        remanining = b[1:]
        remanining_lenght = decode_variable_byte_integer(remanining)
        print(remanining_lenght)
        print(len(b))
        # Recive Maximum
        if p.Property.get('Receive Maximum') == None:
            raise PachetError('Proprietatea Receive Maximum lipseste')
        camp_porp = propertyNameToBytes('Receive Maximum')
        camp_porp += int(p.Property.get('Receive Maximum')).to_bytes(2, 'big')

        # Session Expiry Interval
        if p.Session_Clean_Present == False:
            if p.Property.get('Session Expiry Interval') == None:
                raise PachetError('Proprietatea Session Expiry Interval lipseste')
            camp_porp += propertyNameToBytes('Session Expiry Interval')
            camp_porp += int(p.Property.get("Session Expiry Interval")).to_bytes(4, byteorder='big')

        # Maximum Packet Size
        if p.Property.get('Maximum Packet Size') == None:
            raise PachetError('Proprietatea Maximum Packet Size lipseste')
        camp_porp += propertyNameToBytes('Maximum Packet Size')
        camp_porp += int(p.Property.get('Maximum Packet Size')).to_bytes(4, 'big')

        print(decode_propertyes(camp_porp,len(camp_porp)))

