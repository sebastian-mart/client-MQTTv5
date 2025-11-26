import multiprocessing
import sys
import logging
from PyQt5.QtWidgets import QApplication

import app
import loginWindow
import mqtt

logging.basicConfig(level=logging.DEBUG,
                    format='%(asctime)s: %(name)s - %(levelname)s -> %(message)s',
                    handlers=[
                        logging.FileHandler('logger.log'),
                        logging.StreamHandler()
                    ])

logger=logging.getLogger(__name__)

if __name__ == "__main__":
    close_event = multiprocessing.Event()
    login_infoq = multiprocessing.Queue(1)
    login_process = multiprocessing.Process(target=loginWindow.run, args=(login_infoq, ))
    login_process.start()
    login_process.join()
    login_info = login_infoq.get_nowait()
    login_infoq.close()
    print(login_info)
    mqtt_coection = mqtt.MQTT(host = login_info.get('broker'), clientID=login_info.get('clientID'),close_event=close_event)

    app_process = multiprocessing.Process(target=app.run, args=(close_event, mqtt_coection,))
    mqtt_process = multiprocessing.Process(target = mqtt_coection.run, args=())
    mqtt_process.start()
    app_process.start()
    app_process.join()
    mqtt_process.join()