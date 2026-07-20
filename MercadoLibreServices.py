import json
import pandas as pd
from selenium import webdriver
from selenium.common.exceptions import (TimeoutException,NoSuchElementException,WebDriverException)
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from config import Config
from Logger import Logger
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter


class MercadoLibreServices:
    def __init__(self):
        self.logger = Logger()
        self.driver = None
        self.wait = None

    # ============================================
    # Iniciar sesion obligatoriamente en mercado libre de manera manual por politicas de privacidad de la pagina, para realizar busquedas debe de estar autenticado en la web
    # ============================================

    def wait_for_login(self):
        print()
        print("=" * 60)
        print("INICIO DE SESIÓN REQUERIDO")
        print("=" * 60)
        print("Completa manualmente el inicio de sesión "
              "en Mercado Libre.")
        print("Cuando hayas terminado, vuelve a esta consola "
              "y presiona ENTER.")
        input()
        self.logger.info("Inicio de sesión completado manualmente")

    # ============================================
    # Cargar productos enlistados en el JSON
    # ============================================

    def load_products(self):
        self.logger.info(f"Leyendo archivo: "f"{Config.INPUT_FILE}")
        with open(Config.INPUT_FILE,"r",encoding=Config.JSON_ENCODING) as file:
            products = json.load(file)
        self.logger.info(f"Productos cargados: "f"{len(products)}")
        return products

    # ============================================
    # Inicar webdriver
    # ============================================

    def start_driver(self):
        try:
            options = webdriver.ChromeOptions()
            """
            Esta parte se debe de reemplazar por el perfil de chrome de la persona que ejecute el proceso.
            Sobre este perfil iniciar sesion de mercado libre (Obligatorio)
            Se debe de escribir en el buscardor chrome://version/ y copiar la linea que aparece en Ruta del perfil
            ↓
            """  
            options.add_argument(r"--user-data-dir=C:\Users\yhonc\AppData\Local\Google\Chrome\User Data\Default") 
            options.add_argument("--profile-directory=Default")
            options.add_argument("--start-maximized")
            options.add_argument("--force-device-scale-factor=0.9")
            options.add_argument("--high-dpi-support=1")
            self.driver = webdriver.Chrome(options=options)
            self.wait = WebDriverWait(self.driver,Config.WEBDRIVER_TIMEOUT)
            self.logger.info("WebDriver iniciado correctamente")
        except WebDriverException as error:
            self.logger.error(f"Error iniciando WebDriver: "f"{error}")
            raise

    # ============================================
    # Realizar busqueda, Solo despues de que haya iniciado sesión
    # ============================================

    def search_product(self,product_name: str):

        try:
            self.logger.info(f"Buscando producto: "f"{product_name}")
            search_box = self.wait.until(EC.presence_of_element_located((By.NAME,"as_word")))
            search_box.clear()
            search_box.send_keys(product_name)
            search_box.send_keys(Keys.ENTER)
            self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR,"li.ui-search-layout__item")))
            return self.extract_results(product_name)
        except TimeoutException as error:
            self.logger.error(f"Tiempo de espera agotado "f"para {product_name}: "f"{error}")
            return []
        except WebDriverException as error:
            self.logger.error(f"Error de Selenium buscando "f"{product_name}: "f"{error}")
            return []

    # ============================================
    # Extraer los resultados de las busquedas
    # ============================================
    
    def extract_results(self, product_name: str):
        results = []
        products = self.driver.find_elements(By.CSS_SELECTOR,"li.ui-search-layout__item")
        products = products[:Config.MAX_RESULTS]
    
        # ============================================================
        # Guardar los datos basicos antes de navegar
        # ============================================================
    
        product_data = []
        for product in products:
            try:
                price = self.get_text_multiple(
                    product,
                    ["span.poly-price__amount span.andes-money-amount__fraction",
                    "span.andes-money-amount__fraction"])
    
                # ====================================================
                # obtener el vendedor
                # ====================================================
    
                seller = self.get_text_multiple(
                    product,
                    ["span.poly-component__seller",
                    "span.poly-component__seller-name",
                    "div.poly-component__seller",
                    "p.poly-component__seller",
                    "[class*='seller']"])
    
                # ====================================================
                # Obtener la clasificación del vendedor solo si esta disponible
                # ====================================================

                rating = "No disponible"
                try:
                    rating_elements = product.find_elements(By.CSS_SELECTOR,"span.poly-component__review-compacted ""span.polylabel-label")     #Primera busqueda por clasificación visible          
                    for element in rating_elements:                                                                                             # Solo aceptar valores numéricos
                        value = element.text.strip()
                        if value:
                            try:
                                rating_number = float(value.replace(",", "."))
                                if 0 <= rating_number <= 5:
                                    rating = value
                                    break
                            except ValueError:                
                                continue
              
                    if rating == "No disponible":
                        hidden_reviews = product.find_elements(By.CSS_SELECTOR,"span.andes-visually-hidden")                                     #Segunda opción por texto oculto               
                        for review in hidden_reviews:
                            text = review.text.strip()
                            if "Calificación" in text:
                                possible_rating = (
                                    text
                                    .split("Calificación")[1]
                                    .split("de")[0]
                                    .strip())                
                                try:
                                    rating_number = float(possible_rating.replace(",", "."))
                                    if 0 <= rating_number <= 5:
                                        rating = possible_rating              
                                        break                
                                except ValueError:               
                                    continue                
                except Exception as error:
                
                    self.logger.warning(f"No se pudo obtener la calificación: {error}")                
                    rating = "No disponible"
    
                # ====================================================
                # Validar si tiene envio gratis
                # ====================================================
    
                free_shipping = self.get_text_multiple(
                    product,
                    ["div.poly-component__shipping",
                    "span.poly-component__shipping",
                    "p.poly-component__shipping"])
    
                # ====================================================
                # Obtener la Url del producto buscado
                # ====================================================
    
                try:
                    link = product.find_element(By.CSS_SELECTOR,"a.poly-component__title").get_attribute("href")
                except NoSuchElementException:
                    link = None
    
                # ====================================================
                # Guardar el prodiucto de acuerdo a los campos solicitados
                # ====================================================

                self.logger.info(
                    f"RESULTADO FINAL | "
                    f"Producto: {product_name} | "
                    f"Vendedor: {seller} | "
                    f"Calificación: {rating} | "
                    f"Envío: {free_shipping}"
                )

                product_data.append({
                    "Producto": product_name,
                    "Precio": price,
                    "Vendedor": seller,
                    "Calificación": rating,
                    "Envío Gratis": (
                        "Sí"
                        if "Envío gratis" in free_shipping
                        else "No"),
                    "Link": link})
    
            except Exception as error:
                self.logger.error(f"Error extrayendo producto: {error}")
    
        # ============================================================
        # Completar o reemplazar los vendedores no encontrados en el listado
        # ============================================================
    
        for data in product_data:
            vendedor_actual = (data.get("Vendedor") or "").strip()
            link = (data.get("Link") or "").strip()   
            if (vendedor_actual.lower() == "no disponible" and link):
                vendedor_detalle = (self.extract_seller_from_detail(link))
                self.logger.info(f"Vendedor original: "f"{vendedor_actual} | "f"Vendedor detalle: "f"{vendedor_detalle}")
                if (vendedor_detalle and vendedor_detalle != "No disponible"):
                    data["Vendedor"] = vendedor_detalle    
            results.append(data)   
        self.logger.info(f"Resultados encontrados para "f"{product_name}: {len(results)}")
        return results
    
# ============================================
# Extraer el vendedor solo desde el apartado del detalle del producto
# ============================================

    def extract_seller_from_detail(self, link):
    
        try:
            self.logger.info(f"Buscando vendedor en detalle: {link[:80]}")
            self.driver.get(link)
            WebDriverWait(self.driver,Config.WEBDRIVER_TIMEOUT).until(EC.presence_of_element_located((By.CSS_SELECTOR,"div.ui-pdp-seller-summary")))  
            seller_selectors = [
                "a.ui-pdp-seller-summary__link span",
                "a.ui-pdp-seller-summary__link",
                "a.ui-pdp-seller__link-trigger",
                "a.ui-pdp-seller__link",
                "span.ui-pdp-seller__name"]
            seller = "No disponible"    
            for selector in seller_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR,selector)
                    for element in elements:
                        value = element.text.strip()
                        if value:
                            seller = value
                            self.logger.info(f"Vendedor encontrado en detalle: "f"{seller}")
                            break
                    if seller != "No disponible":
                        break
                except Exception:
                    continue    
            return seller    
        except TimeoutException:
            self.logger.warning("No apareció la sección del vendedor")
            return "No disponible"    
        except Exception as error:   
            self.logger.error(f"Error obteniendo vendedor del detalle: "f"{error}")   
            return "No disponible"

    def extract_product_data(self,product_name: str,product):
        price = self.get_text_multiple(product,
            ["span.poly-price__current span.andes-money-amount__fraction",
            "span.andes-money-amount__fraction"])
        seller = "No disponible"
    
        try:
            seller_elements = product.find_elements(By.CSS_SELECTOR,"span.poly-component__seller")
            if seller_elements:
                seller = seller_elements[0].text.strip()
                if not seller:
                    seller = "No disponible"
        except Exception:
            seller = "No disponible"
    
        # ============================================
        # Obtener la clasificación solo si esta disponible
        # ============================================
    
        rating = "No disponible"
    
        try:
            rating_labels = product.find_elements(By.CSS_SELECTOR,"span.poly-component__review-compacted span.polylabel-label")  #Primera opción por clasificacion visible
            for label in rating_labels:
                text = label.text.strip()
                if text and text.replace(".", "", 1).isdigit():
                    rating = text
                    break

            if rating == "No disponible":
                hidden_reviews = product.find_elements(By.CSS_SELECTOR,"span.andes-visually-hidden")                             #Segunda opción por texto visible
                for review in hidden_reviews:
                    text = review.text.strip()
                    if "Calificación" in text:
                        rating = (
                            text
                            .split("Calificación")[1]
                            .split("de")[0]
                            .strip())
                        break
        except Exception:   
            rating = "No disponible"
    
        # ============================================
        # Validar si el producto tiene envio gratis
        # ============================================
    
        free_shipping = self.get_text_multiple(
            product,
            ["div.poly-component__shipping",
             "span.poly-component__shipping",
             "p.poly-component__shipping"])
    
        # ============================================
        # Obtener la Url del producto
        # ============================================
    
        try:
            link = product.find_element(By.CSS_SELECTOR,"a.poly-component__title").get_attribute("href")
        except NoSuchElementException:
            link = "No disponible"
    
        # ============================================
        # Resultado de las busquedaas para luego exportar al excel
        # ============================================
    
        return {
            "Producto": product_name,
            "Precio": price,
            "Vendedor": seller,
            "Calificación": rating,
            "Envío Gratis": (
                "Sí"
                if "envío gratis" in free_shipping.lower()
                else "No"),
            "Link": link}
    
    # ============================================
    # Obtener los textos de varios selectores solo si se va a realizar la busquedaa por selector
    # ============================================

    @staticmethod
    def get_text_multiple(element, selectors):
        for selector in selectors:
            try:
                elements = element.find_elements(By.CSS_SELECTOR,selector)
                for item in elements:
                    value = item.text.strip()
                    if value:
                        return value
            except Exception:
                continue
        return "No disponible"

    # ============================================
    # Generar todas las busquedas
    # ============================================

    def process_products(self):
        products = self.load_products()
        all_results = []
        self.start_driver()
        try:
            self.driver.get(Config.BASE_URL)       #Abrir mercado libre
            self.wait_for_login()                  #Esperar login manual
            for product in products:
                product_name = product.get("producto")
                if not product_name:
                    self.logger.error("Producto sin nombre "
                                      "en el JSON")
                    continue
                results = self.search_product(product_name)
                all_results.extend(results)
        finally:
            self.close_driver()
        return all_results

    # ============================================
    # Cerrar el navegador
    # ============================================

    def close_driver(self):
        if self.driver:
            self.driver.quit()
            self.logger.info("WebDriver cerrado correctamente")

    # ============================================
    # Procesar y exportar excel con los campos solicitados
    # ============================================

    def export_to_excel(self,results):
    
        try:
            dataframe = pd.DataFrame(results,columns=["Producto","Precio","Vendedor","Calificación","Envío Gratis","Link"])
            dataframe["Precio"] = (
                dataframe["Precio"]
                .astype(str)
                .str.replace(".", "", regex=False)
                .str.replace(",", ".", regex=False))
    
            dataframe["Precio"] = pd.to_numeric(dataframe["Precio"],errors="coerce")
            dataframe["Calificación"] = pd.to_numeric(dataframe["Calificación"],errors="coerce")
            Config.OUTPUT_DIR.mkdir(parents=True,exist_ok=True)
            dataframe.to_excel(Config.OUTPUT_FILE,index=False,engine="openpyxl")
            workbook = load_workbook(Config.OUTPUT_FILE)
            worksheet = workbook.active
   
            for cell in worksheet[1]:
                cell.font = Font(bold=True)
                cell.alignment = Alignment(horizontal="center",vertical="center")
    
            headers = {
                cell.value: cell.column
                for cell in worksheet[1]}

    
            if "Precio" in headers:
                price_column = headers["Precio"]
                for row in range(
                    2,
                    worksheet.max_row + 1):
                    worksheet.cell(row=row,column=price_column).number_format = ('$ #,##0')

    
            if "Calificación" in headers:
                rating_column = headers["Calificación"]
                for row in range(
                    2,
                    worksheet.max_row + 1):
                    worksheet.cell(row=row,column=rating_column).number_format = ('0.0')
    
            # ----------------------------------------------------
            # AJUSTAR ANCHO DE COLUMNAS
            # ----------------------------------------------------
    
            for column_cells in worksheet.columns:
                max_length = 0
                column_letter = (get_column_letter(column_cells[0].column))
    
                for cell in column_cells:
                    if cell.value is not None:
                        length = len(
                            str(cell.value))
                        if length > max_length:
                            max_length = length
                worksheet.column_dimensions[column_letter].width = min(max_length + 2,60)
            worksheet.freeze_panes = "A2"
            workbook.save(Config.OUTPUT_FILE)
            self.logger.info(f"Archivo Excel generado correctamente: "f"{Config.OUTPUT_FILE}")
            return Config.OUTPUT_FILE
        except Exception as error:
            self.logger.error(f"Error exportando resultados a Excel: "f"{error}")
            raise