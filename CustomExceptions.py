class MQTTError(Exception):
    pass
class PachetError(MQTTError):
    pass
class ConnectionError(MQTTError):
    pass
class DataTypeError(MQTTError):
    pass
class NoCONNACKError(MQTTError):
    pass
class SesionError(MQTTError):
    pass