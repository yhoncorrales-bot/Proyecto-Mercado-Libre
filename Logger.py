import logging                   #Se utiliza para la gestión de logs.
from config import Config        #Se importa la clase Config para acceder a la configuración del proyecto. QUE DEBE ESTAR ESCRITA DE IGUAl MANERA dentro de los archivos .py (config)


class Logger:
    #Clase encargada de la gestión de logs.
    def __init__(self):
        Config.LOG_DIR.mkdir(
            parents=True,
            exist_ok=True)
        
    #Configuración el logger
        logging.basicConfig(
            filename=Config.LOG_FILE,
            level=logging.INFO,
            format=(
                "%(asctime)s - "
                "%(levelname)s - "
                "%(message)s"),
            encoding="utf-8")
        self.logger = logging.getLogger(__name__)

    def info(self, message: str): self.logger.info(message) #Registra un mensaje de información
    def warning(self, message: str): self.logger.warning(message)  #Registra un mensaje de advertencia
    def error(self, message: str): self.logger.error(message) #Registra un mensaje de error