import sys

from property import property_names, property_number, propertyNameToBytes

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


"""encode connect | pachet arguments->tip:CONNECT,qos(will),retain(will),session_clean_present,keepAlive,
    ClientID,topic,messsage,username,password,property(Recieve Maximum,Session expiry interval,maximum Packet size,
    Will delay Interval)"""
def encodeCONNECT(pachet : Pachet) -> bytes:
    variable_header = len(b'MQTT').to_bytes(2, byteorder='big') + b'MQTT'
    variable_header += int(5).to_bytes(1, byteorder='big')

    # username | password | will retain | will QoS | will flag | clean start | reserved
    connect_flags = (1 << 7) | (1 << 6) | (int(pachet.Retain == True) << 5) | (pachet.QoS << 3) | (1 << 2) | (
            int(pachet.Session_Clean_Present == True) << 1) | 0
    variable_header += connect_flags.to_bytes(1, byteorder='big')
    variable_header += pachet.Keep_Alive.to_bytes(2, byteorder='big')

    # Receive Maximum -- property
    camp_prop = propertyNameToBytes('Receive Maximum')
    camp_prop += int(pachet.Property.get('Receive Maximum')).to_bytes(2, 'big')

    # Session Expiry Interval -- property
    if pachet.Session_Clean_Present == False:
        camp_prop += propertyNameToBytes('Session Expiry Interval')
        camp_prop += int(pachet.Property.get("Session Expiry Interval")).to_bytes(4, byteorder='big')
    # Maximum Packet Size
    camp_prop += propertyNameToBytes('Maximum Packet Size')
    camp_prop += int(pachet.Property.get('Maximum Packet Size')).to_bytes(4, 'big')

    variable_header += encode_variable_byte_integer(len(camp_prop))
    variable_header += camp_prop

    payload = encode_string(pachet.ClientID)

    #Proprietati Will
    #Will Delay Interval
    will_prop = propertyNameToBytes('Will Delay Interval')
    will_prop += int(pachet.Property.get('Will Delay Interval')).to_bytes(4,'big')

    payload += encode_variable_byte_integer(len(will_prop))
    payload += will_prop

    payload += encode_string(pachet.Topic)
    payload += encode_string(pachet.Message)
    payload += encode_string(pachet.Username)
    payload += encode_string(pachet.Password)

    final = (1 << 4).to_bytes(1,'big')
    final += encode_variable_byte_integer(len(variable_header) + len(payload))
    final += (variable_header + payload)
    return final

def encode_pachet(pachet : Pachet) -> bytes:
    if pachet.tip == 'CONNECT':
        return encodeCONNECT(pachet)
    return None


#Cod luat din standardul MQTT
def encode_variable_byte_integer(X : int):
    #if negative raise
    rezultat = None
    while(X > 0):
        encoded_byte = X % 128
        X = X // 128
        if(X > 0):
            encoded_byte = encoded_byte | 128
        if(rezultat == None):
            rezultat = encoded_byte.to_bytes(1,'big')
        else:
            rezultat += encoded_byte.to_bytes(1,'big')
    return rezultat

def encode_string(string : str):
    return len(string).to_bytes(2,'big') + string.encode('utf-8')

if __name__ == '__main__':
        print(encode_string('ana')[3].to_bytes(1,'big'))
