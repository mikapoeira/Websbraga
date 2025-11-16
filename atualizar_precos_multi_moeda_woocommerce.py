import json
import time
from woocommerce import API

# --- Configurações da sua loja ---
# Substitua com os dados da sua loja WooCommerce
wcapi = API(
    url="[CENSORED_WOOCOMMERCE_URL]",          # Ex: "https://minhaloja.com"
    consumer_key="[CENSORED_WC_CONSUMER_KEY]",    # Cole sua Consumer Key aqui
    consumer_secret="[CENSORED_WC_CONSUMER_SECRET]", # Cole sua Consumer Secret aqui
    version="wc/v3",
    timeout=30 # Aumentar o timeout para requisições longas
)

# 1. Preços para a moeda base (BRL)
PRECO_NORMAL_BRL = "29.99"
PRECO_VENDA_BRL = "14.99"

# 2. Preços para as outras moedas
PRECO_NORMAL_OUTRAS_MOEDAS = "14.99" # <--- ALTERADO
PRECO_VENDA_OUTRAS_MOEDAS = "3.99"   # <--- ALTERADO

# 3. Lista de códigos das outras moedas (padrão ISO 4217)
CODIGOS_OUTRAS_MOEDAS = ["AUD", "USD", "GBP", "EUR"]

# 4. Lista de IDs de Produtos a serem IGNORADOS
EXCLUDED_PRODUCT_IDS = [2171, 2172, 2173]


def obter_todos_os_produtos():
    """Busca todos os produtos da loja, lidando com a paginação e tratando erros de API."""
    all_products = []
    page = 1
    while True:
        try:
            print(f"Buscando produtos... Página {page}")
            response = wcapi.get("products", params={"per_page": 100, "page": page})
            response.raise_for_status()
            products_data = response.json()

            if not isinstance(products_data, list):
                print(f"\n❌ Erro: A API não retornou uma lista de produtos. Resposta recebida:\n{products_data}")
                return []

            if not products_data:
                break

            all_products.extend(products_data)
            page += 1

        except Exception as e:
            print(f"\n❌ Falha crítica ao comunicar com a API do WooCommerce.\n   Erro: {e}")
            return []

    print(f"\nTotal de {len(all_products)} produtos encontrados.")
    return all_products

def executar_atualizacao():
    """Orquestra o processo de simulação, confirmação e atualização."""
    produtos = obter_todos_os_produtos()
    if not produtos:
        print("Nenhum produto encontrado.")
        return

    # --- Montagem do Payload (dados para enviar) ---
    
    # 1. Inicia o payload com os preços base em BRL
    data_to_update = {
        "regular_price": PRECO_NORMAL_BRL,
        "sale_price": PRECO_VENDA_BRL
    }

    # 2. Prepara os metadados para as outras moedas # <--- LÓGICA ALTERADA
    meta_data_payload = [
        {"key": "_wcml_custom_prices_status", "value": 1}
    ]
    for currency_code in CODIGOS_OUTRAS_MOEDAS:
        # Preço Normal para a moeda
        meta_data_payload.append({
            "key": f"_regular_price_{currency_code}",
            "value": PRECO_NORMAL_OUTRAS_MOEDAS
        })
        # Preço de Venda para a moeda
        meta_data_payload.append({
            "key": f"_sale_price_{currency_code}",
            "value": PRECO_VENDA_OUTRAS_MOEDAS
        })
        # Preço Ativo (_price) agora é o preço de VENDA
        meta_data_payload.append({
            "key": f"_price_{currency_code}",
            "value": PRECO_VENDA_OUTRAS_MOEDAS
        })
    
    # 3. Adiciona os metadados ao payload principal
    data_to_update["meta_data"] = meta_data_payload
    

    # --- ETAPA 1: SIMULAÇÃO (DRY RUN) ---
    print("\n" + "="*50)
    print("--- MODO DE SIMULAÇÃO (DRY RUN) ---")
    print("="*50 + "\n")

    produtos_para_alterar = []
    for produto in produtos:
        produto_id = produto.get('id')
        
        if produto_id in EXCLUDED_PRODUCT_IDS:
            print(f"Ignorando produto: [ID: {produto_id}] - {produto.get('name')} (na lista de exclusão)")
            print("-" * 20)
            continue
            
        print(f"Produto a ser alterado: [ID: {produto_id}] - {produto.get('name')}")
        print("  Payload completo a ser enviado:")
        print(json.dumps(data_to_update, indent=4))
        print("-" * 20)
        produtos_para_alterar.append(produto)

    print("\n" + "="*50)
    print("--- FIM DA SIMULAÇÃO ---")
    print(f"{len(produtos_para_alterar)} de {len(produtos)} produtos seriam atualizados.")
    print("="*50 + "\n")

    if not produtos_para_alterar:
        print("Nenhum produto para alterar após a exclusão. Encerrando.")
        return

    # --- ETAPA 2: CONFIRMAÇÃO ---
    try:
        confirmacao = input(f"Você deseja APLICAR essas alterações em {len(produtos_para_alterar)} produtos? (s/n): ")
    except KeyboardInterrupt:
        print("\nOperação cancelada.")
        return

    if confirmacao.lower() != 's':
        print("Operação cancelada.")
        return

    # --- ETAPA 3: EXECUÇÃO REAL ---
    print("\n" + "="*50)
    print("--- INICIANDO ATUALIZAÇÃO REAL ---")
    print("="*50 + "\n")
    
    sucesso = 0
    falha = 0
    
    for produto in produtos_para_alterar:
        produto_id = produto.get("id")
        produto_nome = produto.get("name")
        
        print(f"Atualizando produto ID: {produto_id} ({produto_nome})... ", end="")
        
        try:
            wcapi.put(f"products/{produto_id}", data_to_update).raise_for_status()
            print("✅ Sucesso!")
            sucesso += 1
        except Exception as e:
            print(f"❌ Falha! Erro: {e}")
            falha += 1
        
        time.sleep(0.2)

    print("\n--- PROCESSO CONCLUÍDO ---")
    print(f"Total de produtos processados: {len(produtos_para_alterar)}")
    print(f"✅ Atualizados com sucesso: {sucesso}")
    print(f"❌ Falhas: {falha}")

# --- Executa a função principal ---
if __name__ == "__main__":
    print("="*60)
    print("ATENÇÃO: Este script pode modificar produtos na loja.")
    print("Certifique-se de que você fez um BACKUP do banco de dados.")
    print("="*60 + "\n")
    executar_atualizacao()