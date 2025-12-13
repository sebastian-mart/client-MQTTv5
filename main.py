import multiprocessing
import logging

import app


logging.basicConfig(level=logging.DEBUG,
                    format='%(asctime)s: %(name)s - %(levelname)s -> %(message)s',
                    handlers=[
                        logging.FileHandler('logger.log'),
                        logging.StreamHandler()
                    ])

logger=logging.getLogger(__name__)

if __name__ == "__main__":
    lock=multiprocessing.Lock()
    close_event=multiprocessing.Event()
    lock.acquire()
    app_proces = multiprocessing.Process(target=app.run, args=(close_event,lock,))
    app_proces.start()
    app_proces.join()