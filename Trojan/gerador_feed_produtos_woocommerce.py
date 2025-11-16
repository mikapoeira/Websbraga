import pandas as pd
from woocommerce import API
import re # Para limpar a descrição de tags HTML

# --- CONFIGURAÇÃO ---
# Preencha com os dados da sua loja
wcapi = API(
    url="https://websbraga.com/",
    consumer_key="[CENSORED_WOOCOMMERCE_CONSUMER_KEY]",
    consumer_secret="[CENSORED_WOOCOMMERCE_CONSUMER_SECRET]",
    version="wc/v3",
    timeout=60
)

# Defina QUAIS MOEDAS você quer exportar e qual IDIOMA usar para os dados de cada uma.
MOEDAS_PARA_EXPORTAR = {
    # Moeda: Idioma Associado
    "BRL": "pt-br",
    "USD": "en",
    "EUR": "es",
    "AUD": "en",
    "GBP": "en"
}

# Prefixo para os nomes dos arquivos de saída
PREFIXO_ARQUIVO = "google_merchant_feed"

# Mapeamento de campos personalizados (meta fields)
MAPEAMENTO_META_FIELDS = {
    "brand": "_brand",
    "gtin": "_gtin",
    "mpn": "_mpn"
}
# --- FIM DA CONFIGURAÇÃO ---


def limpar_html(texto_html):
    """Remove tags HTML de um texto."""
    if not texto_html: return ""
    return re.sub(re.compile('<.*?>'), '', texto_html)

def obter_valor_meta(meta_data, key_alvo, fallback=''):
    """Busca um valor na lista de metadados de um produto."""
    for item in meta_data:
        if item.get("key") == key_alvo:
            return item.get("value", fallback)
    return fallback

def obter_produtos_por_lingua(lang_code):
    """Busca todos os produtos de um idioma específico, lidando com a paginação."""
    all_products = []
    page = 1
    print(f"\nBuscando produtos (idioma de referência: '{lang_code}')...")
    while True:
        try:
            params = {"per_page": 50, "page": page, "lang": lang_code}
            response = wcapi.get("products", params=params)
            response.raise_for_status()
            products_data = response.json()
            if not products_data: break
            all_products.extend(products_data)
            print(f"  - Lote de {len(products_data)} produtos recebido (total: {len(all_products)})")
            page += 1
        except Exception as e:
            print(f"❌ Falha ao buscar produtos para '{lang_code}'. Erro: {e}")
            return []
    print(f"✅ Total de {len(all_products)} produtos encontrados para '{lang_code}'.")
    return all_products

def gerar_planilhas_merchant():
    """
    Função principal que gera um arquivo XLSX e um CSV para cada moeda.
    """
    # Loop principal itera sobre as moedas que você definiu
    for currency, lang in MOEDAS_PARA_EXPORTAR.items():
        print("="*50)
        print(f"Iniciando processo para a moeda '{currency}' (usando dados do idioma '{lang}')")
        
        produtos_api = obter_produtos_por_lingua(lang)
        
        if not produtos_api:
            print(f"Nenhum produto para processar para '{lang}'. Pulando...")
            continue

        print(f"Processando e formatando dados para a moeda '{currency}'...")
        produtos_formatados = []

        for prod in produtos_api:
            preco_ativo = prod.get("price")
            preco_formatado = f"{preco_ativo} {currency}" if preco_ativo else ""
            disponibilidade = 'in stock' if prod.get('stock_status') == 'instock' else 'out of stock'
            imagem_principal = prod.get("images", [{}])[0].get("src", "") if prod.get("images") else ""

            produtos_formatados.append({
                'id': prod.get('sku', prod.get('id')),
                'title': prod.get('name', ''),
                'description': limpar_html(prod.get('description', '')),
                'link': prod.get('permalink', ''),
                'image_link': imagem_principal,
                'availability': disponibilidade,
                'price': preco_formatado,
                'condition': 'new',
                'brand': obter_valor_meta(prod.get('meta_data', []), MAPEAMENTO_META_FIELDS['brand']),
                'gtin': obter_valor_meta(prod.get('meta_data', []), MAPEAMENTO_META_FIELDS['gtin']),
                'mpn': obter_valor_meta(prod.get('meta_data', []), MAPEAMENTO_META_FIELDS['mpn']),
            })
        
        df = pd.DataFrame(produtos_formatados)
        
        # --- MUDANÇA PRINCIPAL AQUI ---

        # 1. SALVANDO EM XLSX
        nome_arquivo_xlsx = f"{PREFIXO_ARQUIVO}_{currency}.xlsx"
        df.to_excel(nome_arquivo_xlsx, index=False, engine='openpyxl')
        print(f"👍 Arquivo '{nome_arquivo_xlsx}' gerado com sucesso com {len(df)} produtos.")

        # 2. SALVANDO EM CSV (usando Tabulação como separador para segurança)
        nome_arquivo_csv = f"{PREFIXO_ARQUIVO}_{currency}.csv"
        df.to_csv(nome_arquivo_csv, index=False, sep='\t', encoding='utf-8')
        print(f"👍 Arquivo '{nome_arquivo_csv}' gerado com sucesso com {len(df)} produtos.")

    print(f"\n🎉 Processo concluído! Todos os arquivos foram gerados.")


# --- Executa o script ---
if __name__ == "__main__":
    gerar_planilhas_merchant()