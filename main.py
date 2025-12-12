import multiprocessing
import logging

import CustomExceptions
import app
import loginWindow
import mqtt
from pachet import Pachet

logging.basicConfig(level=logging.DEBUG,
                    format='%(asctime)s: %(name)s - %(levelname)s -> %(message)s',
                    handlers=[
                        logging.FileHandler('logger.log'),
                        logging.StreamHandler()
                    ])

logger=logging.getLogger(__name__)

if __name__ == "__main__":
    login_infoq = multiprocessing.Queue(1)
    login_process = multiprocessing.Process(target=loginWindow.run, args=(login_infoq,))
    login_process.start()
    login_process.join()
    if not login_infoq.empty():
        login_info = login_infoq.get_nowait()
        login_infoq.close()

        close_event = multiprocessing.Event()
        print(login_info)

        "Se configureaza pachetul de CONNECT in functie de optiunile alese de utilizator"
        p = Pachet(tip='CONNECT', QoS=2, Retain=False, Session_Clean_Present=False, Keep_Alive=10,
                   ClientID=login_info.get('clientID'),
                   Username=login_info.get('username'), Password=login_info.get('password'),
                   Topic='Will/' + login_info.get('username'), Message=login_info.get('last_will'))
        prop = dict()
        prop['Session Expiry Interval'] = 10
        prop['Receive Maximum'] = 10
        prop['Maximum Packet Size'] = 6000
        prop['Will Delay Interval'] = 200
        p.Property = prop

        "Creeare lock pentru mecanismul de oprire"
        lock = multiprocessing.Lock()
        lock.acquire()
        mqtt_connection = mqtt.MQTT(host=login_info.get('broker'), clientID=login_info.get('clientID'),
                                   close_event=close_event,close_lock=lock)

        mqtt_connection.PachetCONNECT = p

        try:
            mqtt_connection.connect_to_broker()
        except CustomExceptions.MQTTError as e:
            logger.info("Programul s-a oprit la incercarea conectarii")

        app_process = multiprocessing.Process(target=app.run, args=(close_event, mqtt_connection,))
        mqtt_process = multiprocessing.Process(target=mqtt_connection.run, args=())
        mqtt_process.start()
        app_process.start()
        app_process.join()
        mqtt_process.join()
