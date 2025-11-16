# exportador.py

import requests
import json
import re # Usaremos para limpar o HTML da descrição
import os # Adicionado para carregar variáveis de ambiente

# --- INFORMAÇÕES DO SEU SITE ---
SITE_URL = os.environ.get('WOO_SITE_URL') # <<< MUDE AQUI
CONSUMER_KEY = os.environ.get('WOO_CONSUMER_KEY')      # <<< MUDE AQUI
CONSUMER_SECRET = os.environ.get('WOO_CONSUMER_SECRET') # <<< MUDE AQUI

# --- CONFIGURAÇÕES DA REQUISIÇÃO ---
# Documentação: https://woocommerce.github.io/woocommerce-rest-api-docs/?python#list-all-products
params = {
    'per_page': 100, # Puxa até 100 produtos por vez
    'status': 'publish' # Apenas produtos publicados
}

# --- EXECUÇÃO ---
try:
    print("Buscando produtos no WooCommerce...")
    response = requests.get(
        f"{SITE_URL}/wp-json/wc/v3/products",
        auth=(CONSUMER_KEY, CONSUMER_SECRET),
        params=params,
        timeout=30 # Timeout de 30 segundos
    )
    response.raise_for_status() # Lança um erro se a requisição falhar (ex: 401, 404, 500)

    products = response.json()
    print(f"Sucesso! {len(products)} produtos encontrados.")

    # --- FORMATAÇÃO DA BASE DE CONHECIMENTO ---
    knowledge_base_content = "### Base de Conhecimento de Produtos ###\n\n"

    for product in products:
        # Limpa tags HTML da descrição para deixar o texto puro
        clean_description = re.sub(r'<.*?>', '', product.get('description', ''))
        
        knowledge_base_content += f"Produto: {product.get('name', 'N/A')}\n"
        knowledge_base_content += f"Preço: R$ {product.get('price', 'N/A')}\n"
        knowledge_base_content += f"Estoque: {'Em estoque' if product.get('in_stock', False) else 'Fora de estoque'}\n"
        knowledge_base_content += f"Descrição: {clean_description}\n"
        knowledge_base_content += "---\n"

    # Salva o conteúdo em um arquivo de texto
    with open('produtos_base.txt', 'w', encoding='utf-8') as f:
        f.write(knowledge_base_content)
        
    print("\nArquivo 'produtos_base.txt' criado com sucesso!")
    print("Este arquivo agora contém as informações para a BIA.")

except requests.exceptions.RequestException as e:
    print(f"\nERRO: Falha ao conectar com a API do WooCommerce. Verifique a URL e as chaves.")
    print(f"Detalhes do erro: {e}")

except Exception as e:
    print(f"\nUm erro inesperado ocorreu: {e}")