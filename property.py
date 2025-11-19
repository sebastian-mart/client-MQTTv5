
from CustomExceptions import PachetError, DataTypeError

property_names = ['Payload Format Indicator',
                  'Message Expiry Interval',
                  'Content Type',
                  'Response Topic',
                  'Correlation Data',
                  'Subscription Identifier',
                  'Session Expiry Interval',
                  'Assigned Client Identifier',
                  'Server Keep Alive',
                  'Authentication Method',
                  'Authentication Data',
                  'Request Problem Information',
                  'Will Delay Interval',
                  'Request Response Information',
                  'Response Information',
                  'Server Reference',
                  'Reason String',
                  'Receive Maximum',
                  'Topic Alias Maximum',
                  'Topic Alias',
                  'Maximum QoS',
                  'Retain Available',
                  'User Property',
                  'Maximum Packet Size',
                  'Wildcard Subscription Available',
                  'Subscription Identifier Available',
                  'Shared Subscription Available']
property_number = [1,2,3,8,9,11,17,18,19,21,22,23,24,25,26,28,31,33,34,35,36,37,38,39,40,41,42]
byte_type_properties = set([1, 23, 25, 36, 37, 40, 41, 42])
four_byte_integer_properties = set([2,17,24,39])
two_byte_integer_properties = set([19,33,34,35])
string_properties = set([3,8,18,21,26,28,31])
variable_Byte_integer_properties = set([11])
paire_properties = set([38])
def propertyNameToBytes(string : str)->bytes:
    return int(property_number[property_names.index(string)]).to_bytes(1,'big')


def decode_propertyes(input_bytes : bytes, prop_len : int) -> dict:
    prop = dict()
    remeaning = input_bytes
    while prop_len > 0:
        tip = remeaning[0]   # Tehnic vorbind ar trebui decodificat ca variabile byte integer, practic toate au un byte in mqtt v5
        if tip not in property_number:
            raise PachetError(tip + " nu identifica o proprietate")
        val = None
        prop_len -= 1   #Tip
        if tip in byte_type_properties:
            val = remeaning[1]
            remeaning = remeaning[2:]
            prop_len -= 1
        if tip in four_byte_integer_properties:
            val = int.from_bytes(remeaning[1:1+4], 'big')
            remeaning = remeaning[1+4:]
            prop_len -= 4
        if tip in two_byte_integer_properties:
            val = int.from_bytes(remeaning[1:1+2],'big')
            remeaning = remeaning[1+2:]
            prop_len -= 2
        if tip in string_properties:
            len_str = remeaning[1:1+2]
            string = remeaning[1+2:1+2+int.from_bytes(len_str,'big')]
            val = string.decode('utf-8')
            remeaning = remeaning[1+2+int.from_bytes(len_str,'big'):]
            prop_len -= 2   #Lungimea stringului
            prop_len -= len_str
        if tip in variable_Byte_integer_properties:
            val = decode_variable_byte_integer(remeaning[1:])
            remeaning = remeaning[1+len(encode_variable_byte_integer(val)):]
            prop_len -= len(encode_variable_byte_integer(val))
        prop[property_names[property_number.index(tip)]] = val
    return prop


#Cod luat din standardul MQTT
def encode_variable_byte_integer(X : int) -> bytes:

    if X < 0:
        raise DataTypeERROR
    if X == 0:
        return (0).to_bytes(1,'big')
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

#Cod luat din standardul MQTT
def decode_variable_byte_integer(encodedNr : bytes) -> int:
    multiplier = 1
    value = 0
    act = -1
    stop = False
    while stop == False:
        act = act + 1
        encodeByte = encodedNr[act]
        value += ((encodeByte & 127) * multiplier )
        if multiplier > 128*128*128:
            raise PachetError("Pachet formatat eronat")
        multiplier *= 128
        if (encodeByte & 128) == 0:
            stop =True
    return value
def encode_string(string : str):
    return len(string).to_bytes(2,'big') + string.encode('utf-8')

if __name__ == '__main__':
    a = int(12).to_bytes(2,'big')
    print(4 + int.from_bytes(a,'big'))
    a = encode_variable_byte_integer(129)
    print(a)
    a = a + (3).to_bytes(1,'big')
    print(a)
    print(decode_variable_byte_integer(a))