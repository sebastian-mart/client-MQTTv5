import multiprocessing
import sys
import logging
from PyQt5.QtWidgets import QApplication
from app import run

logging.basicConfig(level=logging.DEBUG,
                    format='%(asctime)s: %(name)s - %(levelname)s -> %(message)s',
                    handlers=[
                        logging.FileHandler('logger.log'),
                        logging.StreamHandler()
                    ])

logger=logging.getLogger(__name__)

if __name__ == "__main__":
    close_event = multiprocessing.Event()
    app_process = multiprocessing.Process(target=run, args=(close_event, ))
    app_process.start()
