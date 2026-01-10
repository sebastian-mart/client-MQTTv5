from PyQt5.QtCore import fixed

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
    def __init__(self,tip = None, dup = None, QoS = None, Retain = None, PachetID = None, \
                 Session_Clean_Present = None, Keep_Alive = None, Return_Code = None , \
                 ClientID = None, Topic = None, Message = None, Username = None, Password = None, \
                 Property = None):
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
    connect_flags = (1 << 7) | (1 << 6) | (int(pachet.Retain == True) << 5) | (pachet.QoS << 3) | (1 << 2) | 0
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
    payload += len(encode_string(pachet.Message)).to_bytes(2,'big') + encode_string(pachet.Message)
    if pachet.Username == None:
        raise PachetError("Campul Usernmae este None")
    payload += encode_string(pachet.Username)
    if pachet.Password == None:
        raise PachetError("Campul Password este None")
    payload += len(encode_string(pachet.Password)).to_bytes(2,'big') + encode_string(pachet.Password)

    #Construire fixed header si unire cu variable header si payload
    final = (1 << 4).to_bytes(1,'big')    #Tipul pachetului
    final += encode_variable_byte_integer(len(variable_header) + len(payload))
    final += (variable_header + payload)
    return final


def decodeCONNACK(byte_input : bytes) -> Pachet:
    pachet = Pachet(tip = 'CONNACK')
    remanining_lenght = decode_variable_byte_integer(byte_input[1:])
    remanining = byte_input[1 + len(encode_variable_byte_integer(remanining_lenght)):]
    if remanining_lenght != len(remanining):
        raise PachetError('Pachetul nu are dimensiunea corespunzatoare')
    #Variable Header
    #Verficare connect flags
    if remanining[0] >> 1 != 0:
        raise PachetError("Biti 7-1 din Connect Acknowledge Flags trebuie sa fie 0")
    pachet.Session_Clean_Present = (remanining[0] & 1 == 1)
    pachet.Return_Code = remanining[1]

    remanining = remanining[2:]
    len_prop = decode_variable_byte_integer(remanining)
    remanining = remanining[len(encode_variable_byte_integer(len_prop)):]
    prop = decode_propertyes(remanining[0:len_prop],len_prop)
    pachet.Property = prop
    remanining = remanining[len_prop:]
    if len(remanining) != 0:
        raise PachetError('Pachet primit formatat gresit')
    return pachet

# PUBLISH

def encodePUBLISH(pachet : Pachet) -> bytes:
    if pachet.dup == None or pachet.QoS == None or pachet.Retain == None:
        raise PachetError('Unul din campurile dup QoS sau Retain sunt None')
    if pachet.QoS > 2 or pachet.QoS < 0:
        raise PachetError('QoS trebuie sa fie intre 0 si 2')
    #type    DUP     QoS    Retain
    fixed = (3 << 4 | (int(pachet.dup) << 3) | (pachet.QoS << 1) | int(pachet.Retain)).to_bytes(1,'big')

    if pachet.Topic == None:
        raise PachetError('Campul topic name este None')
    len_topi_name = len(pachet.Topic).to_bytes(2,'big')
    topic_name = pachet.Topic.encode('utf-8')
    variable_header = len_topi_name + topic_name
    if pachet.QoS > 0 and pachet.PachetID == None:
        raise PachetError('Lipseste pachetID la publish cu QoS > 0')
    if pachet.QoS > 0:
        variable_header += pachet.PachetID.to_bytes(2,'big')
    variable_header += (0).to_bytes(1,'big') #No properties
    if pachet.Message == None:
        raise PachetError('Mesajul are valoarea None')
    payload = len(pachet.Message).to_bytes(2,'big')
    payload += pachet.Message.encode('utf-8')

    fixed += encode_variable_byte_integer(len(variable_header) + len(payload))
    final = fixed + variable_header + payload
    return final

def decodePUBLISH(byte_input : bytes) -> Pachet:
    pachet = Pachet(tip='PUBLISH')
    #Publish flags
    pachet.dup = (byte_input[0] & (1 << 3)) == 1
    pachet.QoS = (byte_input[0] & (3 << 1)) >> 1
    if pachet.QoS > 2 or pachet.QoS < 0:
        raise PachetError('QoS trebuie sa fie intre 0 si 2')
    pachet.Retain = (byte_input[0] & 1) == 1
    remanining_lenght = decode_variable_byte_integer(byte_input[1:])
    remanining = byte_input[1 + len(encode_variable_byte_integer(remanining_lenght)):]
    if remanining_lenght != len(remanining):
        raise PachetError('Pachetul nu are dimensiunea corespunzatoare')
    #Variable header
    len_topic_name = int.from_bytes(remanining[0:2], 'big')
    topic_name = remanining[2:2+len_topic_name]
    pachet.Topic = topic_name.decode('utf-8')
    remanining = remanining[2+len_topic_name:]
    #Un pachet publish cu qos 0 nu are PACHET ID
    if pachet.QoS > 0:
        pachet.PachetID = int.from_bytes(remanining[0:2],'big')
        remanining = remanining[2:]
    len_prop = decode_variable_byte_integer(remanining)
    remanining = remanining[len(encode_variable_byte_integer(len_prop)):]
    prop = decode_propertyes(remanining[0:len_prop],len_prop)
    pachet.Property = prop
    #Payload
    remanining = remanining[len_prop:]
    len_msg = int.from_bytes(remanining[0:2],'big')
    pachet.Message = remanining[2:2+len_msg].decode('utf-8')

    return pachet

#PUBACK
def encodePUBACK(pachet : Pachet) -> bytes:
    fixed = (4 << 4).to_bytes(1,'big')

    if pachet.PachetID == None:
        raise PachetError('Campul PachetID este None')
    variable_header = pachet.PachetID.to_bytes(2,'big')
    if pachet.Return_Code == None:
        raise PachetError('Campul Return Code are valoarea None')
    variable_header += pachet.Return_Code.to_bytes(1,'big')
    variable_header += (0).to_bytes(1,'big')  #Nu se trimit proprietati
    fixed = fixed + encode_variable_byte_integer(len(variable_header)) + variable_header
    return fixed

def decodePUBACK(byte_input : bytes) -> Pachet:
    pachet = Pachet(tip='PUBACK')
    remanining_lenght = decode_variable_byte_integer(byte_input[1:])
    remanining = byte_input[1 + len(encode_variable_byte_integer(remanining_lenght)):]
    if remanining_lenght != len(remanining):
        raise PachetError('Pachetul nu are dimensiunea corespunzatoare')
    pachet.PachetID = int.from_bytes(remanining[0:2],'big')
    if remanining_lenght == 2:
        pachet.Return_Code = 0
    else:
        remanining = remanining[2:]
        pachet.Return_Code=remanining[0]
    if remanining_lenght < 4:
        pass
    else:
        remanining = remanining[1:]
        len_prop = decode_variable_byte_integer(remanining)
        remanining = remanining[len(encode_variable_byte_integer(len_prop)):]
        pachet.Property = decode_propertyes(remanining[0:len_prop], len_prop)
    return pachet

#PUBREC
def encodePUBREC(pachet : Pachet) -> bytes:
    fixed = (5 << 4).to_bytes(1,'big')

    if pachet.PachetID == None:
        raise PachetError('Campul PachetID este None')
    variable_header = pachet.PachetID.to_bytes(2,'big')
    if pachet.Return_Code == None:
        raise PachetError('Campul Return Code are valoarea None')
    variable_header += pachet.Return_Code.to_bytes(1,'big')
    variable_header += (0).to_bytes(1,'big')  #Nu se trimit proprietati
    fixed = fixed + encode_variable_byte_integer(len(variable_header)) + variable_header
    return fixed

def decodePUBREC(byte_input : bytes) -> Pachet:
    pachet = Pachet(tip='PUBREC')
    remanining_lenght = decode_variable_byte_integer(byte_input[1:])
    remanining = byte_input[1 + len(encode_variable_byte_integer(remanining_lenght)):]
    if remanining_lenght != len(remanining):
        raise PachetError('Pachetul nu are dimensiunea corespunzatoare')
    pachet.PachetID = int.from_bytes(remanining[0:2],'big')
    if remanining_lenght == 2:
        pachet.Return_Code = 0
    else:
        remanining = remanining[2:]
        pachet.Return_Code=remanining[0]
    if remanining_lenght < 4:
        pass
    else:
        remanining = remanining[1:]
        len_prop = decode_variable_byte_integer(remanining)
        remanining = remanining[len(encode_variable_byte_integer(len_prop)):]
        pachet.Property = decode_propertyes(remanining[0:len_prop], len_prop)
    return pachet

#PUBREL
def encodePUBREL(pachet : Pachet) -> bytes:
    fixed = (6 << 4 | 2).to_bytes(1,'big')
    if pachet.PachetID == None:
        raise PachetError('Campul PachetID este None')
    variable_header = pachet.PachetID.to_bytes(2,'big')
    if pachet.Return_Code == None:
        raise PachetError('Campul Return Code are valoarea None')
    variable_header += pachet.Return_Code.to_bytes(1,'big')
    variable_header += (0).to_bytes(1,'big')  #Nu se trimit proprietati
    fixed = fixed + encode_variable_byte_integer(len(variable_header)) + variable_header
    return fixed

def decodePUBREL(byte_input : bytes) -> Pachet:
    pachet = Pachet(tip='PUBREL')
    remanining_lenght = decode_variable_byte_integer(byte_input[1:])
    remanining = byte_input[1 + len(encode_variable_byte_integer(remanining_lenght)):]
    if remanining_lenght != len(remanining):
        raise PachetError('Pachetul nu are dimensiunea corespunzatoare')
    pachet.PachetID = int.from_bytes(remanining[0:2],'big')
    if remanining_lenght == 2:
        pachet.Return_Code = 0
    else:
        remanining = remanining[2:]
        pachet.Return_Code=remanining[0]
    if remanining_lenght < 4:
        pass
    else:
        remanining = remanining[1:]
        len_prop = decode_variable_byte_integer(remanining)
        remanining = remanining[len(encode_variable_byte_integer(len_prop)):]
        pachet.Property = decode_propertyes(remanining[0:len_prop], len_prop)
    return pachet

#PUBCOMP
def encodePUBCOMP(pachet : Pachet) -> bytes:
    fixed = (7 << 4).to_bytes(1,'big')
    if pachet.PachetID == None:
        raise PachetError('Campul PachetID este None')
    variable_header = pachet.PachetID.to_bytes(2,'big')
    if pachet.Return_Code == None:
        raise PachetError('Campul Return Code are valoarea None')
    variable_header += pachet.Return_Code.to_bytes(1,'big')
    variable_header += (0).to_bytes(1,'big')  #Nu se trimit proprietati
    fixed = fixed + encode_variable_byte_integer(len(variable_header)) + variable_header
    return fixed

def decodePUBCOMP(byte_input : bytes) -> Pachet:
    pachet = Pachet(tip='PUBCOMP')
    remanining_lenght = decode_variable_byte_integer(byte_input[1:])
    remanining = byte_input[1 + len(encode_variable_byte_integer(remanining_lenght)):]
    if remanining_lenght != len(remanining):
        raise PachetError('Pachetul nu are dimensiunea corespunzatoare')
    pachet.PachetID = int.from_bytes(remanining[0:2],'big')
    if remanining_lenght == 2:
        pachet.Return_Code = 0
    else:
        remanining = remanining[2:]
        pachet.Return_Code=remanining[0]
    if remanining_lenght < 4:
        pass
    else:
        remanining = remanining[1:]
        len_prop = decode_variable_byte_integer(remanining)
        remanining = remanining[len(encode_variable_byte_integer(len_prop)):]
        pachet.Property = decode_propertyes(remanining[0:len_prop], len_prop)
    return pachet

#SUBSCRIBE
def encodeSUBSCRIBE(pachet : Pachet) -> bytes:
    fixed = (8 << 4 | 2).to_bytes(1,'big')
    if pachet.PachetID == None:
        raise PachetError('Campul PachetID este None')
    variable_header = pachet.PachetID.to_bytes(2,'big')
    variable_header += (0).to_bytes(1,'big')  #Nu se trimit proprietati

    #Payload
    if pachet.Topic == None:
        raise PachetError('Campul Topic este None')
    payload = encode_string(pachet.Topic)
    if pachet.QoS == None:
        raise PachetError("Campul QoS este None")
    if pachet.QoS < 0 or pachet.QoS > 2:
        raise PachetError('QoS trebuie sa fie intre 0 si 2')
    # rezerved     retain handling   maximum QoS
    payload += (0 | (1 << 4)  |  pachet.QoS).to_bytes(1,'big')
    fixed += encode_variable_byte_integer(len(variable_header) + len(payload))
    return fixed + variable_header + payload

#SUBACK
def decodeSUBACK(byte_input : bytes) -> Pachet:
    pachet = Pachet(tip='SUBACK')
    remanining_lenght = decode_variable_byte_integer(byte_input[1:])
    remanining = byte_input[1 + len(encode_variable_byte_integer(remanining_lenght)):]
    if remanining_lenght != len(remanining):
        raise PachetError('Pachetul nu are dimensiunea corespunzatoare')
    pachet.PachetID = int.from_bytes(remanining[0:2],'big')
    #Proprietati
    remanining = remanining[2:]
    len_prop = decode_variable_byte_integer(remanining)
    remanining = remanining[len(encode_variable_byte_integer(len_prop)):]
    pachet.Property = decode_propertyes(remanining[0:len_prop], len_prop)

    #Payload
    remanining = remanining[len_prop:]
    pachet.Return_Code = remanining[0]
    return pachet

#PINGREQ
def encodePINGREQ(pachet : Pachet) -> bytes:
    fixed = (12 << 4).to_bytes(1,'big')
    fixed += (0).to_bytes(1,'big')
    return fixed

#PINGRESP
def decodePINGRESP(byte_input : bytes) -> Pachet:
    pachet = Pachet(tip='PINGRESP')
    remanining_lenght = decode_variable_byte_integer(byte_input[1:])
    remanining = byte_input[1 + len(encode_variable_byte_integer(remanining_lenght)):]
    if remanining_lenght != len(remanining):
        raise PachetError('Pachetul nu are dimensiunea corespunzatoare')
    return pachet

#DISCONNECT
def encodeDISCONNECT(pachet : Pachet) -> bytes:
    fixed = (14 << 4).to_bytes(1, 'big')
    fixed += (0).to_bytes(1, 'big')

    if pachet.Return_Code == None:
        raise PachetError('Campul Return Code este None')
    variable_header = pachet.Return_Code.to_bytes(1,'big')
    variable_header += (0).to_bytes(1,'big')  #Nu se trimit proprietati
    fixed = fixed + encode_variable_byte_integer(len(variable_header))
    return fixed + variable_header

def decodeDISCONNECT(byte_input : bytes) -> Pachet:
    pachet = Pachet(tip = 'DISCONNECT')
    remanining_lenght = decode_variable_byte_integer(byte_input[1:])
    remanining = byte_input[1 + len(encode_variable_byte_integer(remanining_lenght)):]
    if remanining_lenght != len(remanining):
        raise PachetError('Pachetul nu are dimensiunea corespunzatoare')
    pachet.Return_Code = remanining[0]
    remanining = remanining[1:]
    len_prop = decode_variable_byte_integer(remanining)
    remanining = remanining[len(encode_variable_byte_integer(len_prop)):]
    pachet.Property = decode_propertyes(remanining[0:len_prop], len_prop)
    return pachet

def decode_pachet(byte_input : bytes) -> Pachet:
    tip = byte_input[0] >> 4
    if tip == 2: #CONNACK
        return decodeCONNACK(byte_input)
    elif tip == 3: #PUBLISH
        return decodePUBLISH(byte_input)
    elif tip == 4: #PUBACK
        return decodePUBACK(byte_input)
    elif tip == 5: #PUBREC
        return decodePUBREC(byte_input)
    elif tip == 6: #PUBREL
        return decodePUBREL(byte_input)
    elif tip == 7: #PUBCOMP
        return decodePUBCOMP(byte_input)
    elif tip == 9: #SUBACK
        return decodeSUBACK(byte_input)
    elif tip == 13: #PINGRESP
        return decodePINGRESP(byte_input)
    elif tip == 14: #DISCONNECT
        return decodeDISCONNECT(byte_input)
    raise PachetError("Tipul " + str(tip) + "nu exista")

def encode_pachet(pachet : Pachet) -> bytes:
    if pachet.tip == None:
        raise PachetError("Tipul are valoarea None")
    if pachet.tip == 'CONNECT':
        return encodeCONNECT(pachet)
    elif pachet.tip == 'PUBLISH':
        return encodePUBLISH(pachet)
    elif pachet.tip == 'PUBACK':
        return encodePUBACK(pachet)
    elif pachet.tip == 'PUBREC':
        return encodePUBREC(pachet)
    elif pachet.tip == 'PUBREL':
        return encodePUBREL(pachet)
    elif pachet.tip == 'PUBCOMP':
        return encodePUBCOMP(pachet)
    elif pachet.tip == 'SUBSCRIBE':
        return encodeSUBSCRIBE(pachet)
    elif pachet.tip == 'PINGREQ':
        return encodePINGREQ(pachet)
    elif pachet.tip == 'DISCONNECT':
        return encodeDISCONNECT(pachet)
    raise PachetError("Tipul " + pachet.tip + " nu este corect")

if __name__ == '__main__':
    pass

