from MercadoLibreServices import MercadoLibreServices

def main():

    service = MercadoLibreServices()
    results = service.process_products()
    print(f"Total de resultados encontrados: "f"{len(results)}")
    output_file = service.export_to_excel(results)
    print(f"Archivo Excel generado en: "f"{output_file}")

if __name__ == "__main__":

    main()