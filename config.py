from pathlib import Path


class Config:
    BASE_DIR = Path(__file__).resolve().parent
    INPUT_DIR = BASE_DIR / "Input"
    INPUT_FILE = (INPUT_DIR / "Productos.json")
    OUTPUT_DIR = BASE_DIR / "output"
    OUTPUT_FILE = (OUTPUT_DIR / "Resultados.xlsx")
    LOG_DIR = (BASE_DIR / "logs")
    LOG_FILE = (LOG_DIR / "mercado_libre.log")
    JSON_ENCODING = "utf-8"
    BASE_URL = ("https://www.mercadolibre.com.co/")
    MAX_RESULTS = 5
    WEBDRIVER_TIMEOUT = 20

    EXCEL_COLUMNS = [
        "Producto",
        "Precio",
        "Vendedor",
        "Calificación",
        "Envío Gratis",
        "Link"]
    