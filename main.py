import sys
import logging
from PyQt5.QtWidgets import QApplication
from app import App

logging.basicConfig(level=logging.DEBUG,
                    format='%(asctime)s: %(name)s - %(levelname)s -> %(message)s',
                    handlers=[
                        logging.FileHandler('logger.log'),
                        logging.StreamHandler()
                    ])

logger=logging.getLogger(__name__)

# Press the green button in the gutter to run the script.
if __name__ == "__main__":
    app = QApplication(sys.argv)

    application = App()
    application.run()

    sys.exit(app.exec_())
# See PyCharm help at https://www.jetbrains.com/help/pycharm/
