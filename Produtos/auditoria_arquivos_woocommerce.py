import os
import pandas as pd
from woocommerce import API
from urllib.parse import urlparse

# --- Configurações Iniciais ---
# PREENCHA COM OS DADOS DA SUA LOJA WOOCOMMERCE
WC_URL = os.environ.get('WOO_COMMERCE_URL')  # Coloque o URL do seu site aqui
WC_KEY = os.environ.get('WOO_COMMERCE_CONSUMER_KEY')      # Sua Consumer Key
WC_SECRET = os.environ.get('WOO_COMMERCE_CONSUMER_SECRET')   # Seu Consumer Secret

# CAMINHO BASE ONDE OS ARQUIVOS DEVERIAM ESTAR NO SEU PC
# Use 'r' antes da string para o Python não se enrolar com as barras invertidas '\'
LOCAL_UPLOADS_BASE_PATH = r"C:\Users\User\Desktop\uploads"

# PARTE DO URL QUE A GENTE VAI IGNORAR PARA MONTAR O CAMINHO LOCAL
# Baseado no seu exemplo, o caminho relevante começa depois de '/wp-content/uploads/'
# Se na sua loja for diferente, ajuste aqui.
URL_PREFIX_TO_REMOVE = "/wp-content/uploads/"


# --- Passo 1: Puxar os produtos da API do WooCommerce ---
print("Conectando na sua loja pra buscar os produtos de download...")
try:
    wcapi = API(
        url=WC_URL,
        consumer_key=WC_KEY,
        consumer_secret=WC_SECRET,
        version="wc/v3",
        timeout=30
    )

    all_products = []
    page = 1
    print("Buscando produtos... Isso pode demorar um pouco se você tiver muitos.")
    while True:
        # A gente já pede pra API filtrar e trazer só os produtos que são 'downloadable'
        products = wcapi.get("products", params={"per_page": 100, "page": page, "downloadable": True}).json()
        if not products:
            break
        all_products.extend(products)
        page += 1

    print(f"Sucesso! {len(all_products)} produtos com download foram encontrados.")

except Exception as e:
    print(f"Deu ruim pra conectar no WooCommerce: {e}")
    print("Confere a URL, as chaves de API e se a API REST está ativa.")
    exit()


# --- Passo 2: Verificar cada arquivo e listar os ausentes ---
print("\nIniciando a varredura... Checando quem tá faltando na sua pasta local.")
missing_files_report = []

for product in all_products:
    product_name = product.get('name', 'Produto Sem Nome')
    downloads = product.get('downloads', [])

    if not downloads:
        continue # Se tá marcado como 'downloadable' mas não tem link, a gente pula.

    for download in downloads:
        file_url = download.get('file')
        if not file_url:
            continue

        try:
            # Aqui a gente quebra o URL pra pegar só o caminho
            parsed_url = urlparse(file_url)
            url_path = parsed_url.path

            # Agora, a gente "corta" o início do URL que não interessa
            if URL_PREFIX_TO_REMOVE in url_path:
                relative_path = url_path.split(URL_PREFIX_TO_REMOVE, 1)[1]
            else:
                # Se o prefixo não for encontrado, algo está estranho com o URL
                print(f"  - [AVISO] O prefixo '{URL_PREFIX_TO_REMOVE}' não foi achado no link do produto '{product_name}'. Pulando este arquivo.")
                continue

            # Monta o caminho completo que o arquivo DEVERIA ter no seu PC
            # Normalizamos as barras para o padrão do Windows
            relative_path_normalized = relative_path.replace('/', os.sep)
            expected_local_path = os.path.join(LOCAL_UPLOADS_BASE_PATH, relative_path_normalized)

            # A checagem final: o arquivo existe ou não?
            if not os.path.isfile(expected_local_path):
                # Se não existe, a gente anota na nossa lista de desaparecidos.
                print(f"  - [FALTANDO] Arquivo do produto '{product_name}' não encontrado.")
                missing_files_report.append({
                    "Produto": product_name,
                    "Caminho Local Esperado": expected_local_path,
                    "URL Original do Arquivo": file_url
                })

        except Exception as e:
            print(f"  - [ERRO] Ocorreu um problema ao processar o arquivo do produto '{product_name}': {e}")


# --- Passo 3: Gerar a planilha com o resultado ---
print("\nFinalizando o serviço e montando a planilha...")

if not missing_files_report:
    print("\nParabéns, meu chapa! Pelo visto tá tudo no lugar. Nenhum arquivo faltando foi detectado.")
else:
    # Usando o pandas pra criar o Excel de forma profissa
    df = pd.DataFrame(missing_files_report)
    output_filename = "relatorio_arquivos_faltando.xlsx"

    try:
        df.to_excel(output_filename, index=False)
        print(f"\n--- Relatório Final ---")
        print(f"{len(missing_files_report)} arquivos estão faltando na sua pasta local.")
        print(f"Uma planilha chamada '{output_filename}' foi criada com todos os detalhes.")
        print("-----------------------")
    except Exception as e:
        print(f"\nDeu ruim na hora de criar o arquivo Excel: {e}")