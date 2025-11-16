# -*- coding: utf-8 -*-
import requests
import pandas as pd
import sys
import os

# ==============================================================================
# CONFIGURE AQUI (ALTERE AS 3 LINHAS ABAIXO)
# ==============================================================================
# Coloque a URL do seu site SEM a barra no final.
SITE_URL = 'https://loja.websbraga.com'
# Suas credenciais da API do WooCommerce.
CONSUMER_KEY = os.environ.get('WOOCOMMERCE_CONSUMER_KEY', '[CENSORED_WOOCOMMERCE_CONSUMER_KEY]')
CONSUMER_SECRET = os.environ.get('WOOCOMMERCE_CONSUMER_SECRET', '[CENSORED_WOOCOMMERCE_CONSUMER_SECRET]')
# ==============================================================================

def fetch_all_products():
    """
    Busca todos os produtos da loja via API, lidando com a paginação.
    """
    all_products = []
    page = 1
    
    # The API endpoint for products.
    url = f"{SITE_URL}/wp-json/wc/v3/products"
    
    # Parameters for authentication and pagination.
    params = {
        'consumer_key': CONSUMER_KEY,
        'consumer_secret': CONSUMER_SECRET,
        'per_page': 100 # Maximum allowed per page.
    }

    print("Iniciando a busca de produtos... Isso pode levar um tempo se a loja for grande.")
    
    while True:
        try:
            params['page'] = page
            response = requests.get(url, params=params, timeout=30)
            # Raises an exception for bad status codes (4xx or 5xx).
            response.raise_for_status()
            
            products_on_page = response.json()
            
            # If the page is empty, we've reached the end.
            if not products_on_page:
                break
            
            all_products.extend(products_on_page)
            print(f"Página {page} carregada, {len(all_products)} produtos encontrados até agora...")
            page += 1

        except requests.exceptions.RequestException as e:
            print(f"\nERRO FATAL: Falha ao conectar com a API: {e}", file=sys.stderr)
            print("Verifique a URL do site e suas credenciais da API.", file=sys.stderr)
            return None
        except Exception as e:
            print(f"\nERRO INESPERADO: {e}", file=sys.stderr)
            return None

    print(f"\nBusca finalizada! Total de {len(all_products)} produtos encontrados.")
    return all_products

def extract_download_info(products):
    """
    Filtra os produtos baixáveis e extrai as informações de download.
    """
    if not products:
        return []

    print("Analisando produtos e extraindo informações de download...")
    download_report = []

    for product in products:
        # We only care about products marked as downloadable.
        if product.get('downloadable'):
            product_id = product.get('id')
            product_name = product.get('name')
            product_sku = product.get('sku', 'N/A')
            
            download_files = product.get('downloads', [])
            if not download_files:
                entry = {
                    'ID do Produto': product_id,
                    'SKU': product_sku,
                    'Nome do Produto': product_name,
                    'Nome do Arquivo': 'NENHUM ARQUIVO CONFIGURADO',
                    'Local Salvo (Caminho/URL)': 'N/A'
                }
                download_report.append(entry)
            else:
                for download_file in download_files:
                    entry = {
                        'ID do Produto': product_id,
                        'SKU': product_sku,
                        'Nome do Produto': product_name,
                        'Nome do Arquivo': download_file.get('name', 'Sem nome'),
                        'Local Salvo (Caminho/URL)': download_file.get('file', 'CAMINHO NÃO ENCONTRADO')
                    }
                    download_report.append(entry)

    return download_report

# ==============================================================================
# >> NOVA FUNÇÃO PARA SALVAR EM EXCEL (.XLSX) <<
# ==============================================================================
def save_report_to_excel(report_data):
    """
    Salva o relatório em um arquivo .xlsx usando a biblioteca pandas.
    """
    if not report_data:
        print("\nNenhum produto baixável encontrado para gerar o relatório.")
        return

    output_filename = 'relatorio_downloads.xlsx'
    
    print(f"\nCriando o arquivo Excel: {output_filename}...")
    
    try:
        # Creates a DataFrame, which is like a spreadsheet in memory.
        df = pd.DataFrame(report_data)

        # Saves the DataFrame to an Excel file.
        # `index=False` prevents pandas from writing row numbers to the file.
        df.to_excel(output_filename, index=False, sheet_name='Downloads')
        
        print("-" * 50)
        print(f"\nSUCESSO! Relatório salvo em '{output_filename}'.")
        print("Abra este arquivo no Excel ou Google Sheets para ver a lista completa.")
        print("-" * 50)
    except Exception as e:
        print(f"\nERRO: Não foi possível salvar o arquivo Excel: {e}", file=sys.stderr)

if __name__ == "__main__":
    # Main execution block.
    all_products_data = fetch_all_products()
    if all_products_data:
        download_info = extract_download_info(all_products_data)
        # The function call is updated to the new Excel function.
        save_report_to_excel(download_info)