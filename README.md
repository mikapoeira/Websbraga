# Sobre o Projeto: Websbraga

Este projeto é uma suíte de automação e gerenciamento para lojas baseadas na plataforma WooCommerce. Composto por um conjunto de scripts em Python, ele visa otimizar operações de e-commerce, desde a atualização de preços e geração de relatórios até a implementação de um chatbot para atendimento ao cliente e a criação de feeds de produtos para campanhas de marketing.

A solução interage diretamente com a API REST do WooCommerce para ler e modificar dados da loja, além de integrar-se com serviços externos como Google Gemini e Twilio para funcionalidades avançadas de IA e comunicação.

## 🚀 Funcionalidades Principais

*   **Conexão com a API do WooCommerce:** Acessa e manipula dados de produtos de forma programática.
*   **Atualização de Preços em Massa:** Modifica os preços de todos os produtos da loja, com suporte a múltiplas moedas (BRL, USD, EUR, etc.) e uma lista de exclusão de produtos.
*   **Geração de Relatórios em Excel:**
    *   Cria um relatório (`.xlsx`) listando todos os produtos digitais e os caminhos/URLs dos seus respectivos arquivos para download.
    *   Realiza uma auditoria comparando os arquivos de download da loja com uma pasta local, gerando uma planilha com os arquivos ausentes.
*   **Criação de Feeds para Google Merchant Center:** Exporta o catálogo de produtos em formatos `.xlsx` e `.csv`, customizados para o Google Merchant. O processo é multimoeda e multilíngue.
*   **Chatbot para WhatsApp:**
    *   Implementa um chatbot de atendimento via WhatsApp usando Flask, Twilio e a IA do Google Gemini.
    *   Exporta dados dos produtos do WooCommerce para um arquivo de texto (`.txt`) que serve como base de conhecimento para o chatbot.

## 📂 Visão Geral dos Módulos/Arquivos

*   `atualizar_precos_multi_moeda_woocommerce.py`: Script principal para a atualização em lote dos preços dos produtos. Ele opera com um modo de simulação ("dry run") antes de aplicar as mudanças reais, garantindo segurança na operação.

*   `gerar_relatorio_downloads_woocommerce.py`: Conecta-se à loja, busca todos os produtos marcados como "baixáveis" e gera uma planilha `relatorio_downloads.xlsx` com os detalhes de cada arquivo associado.

*   `Produtos/auditoria_arquivos_woocommerce.py`: Ferramenta de auditoria que verifica se os arquivos de produtos digitais registrados no WooCommerce existem em um diretório local especificado. Gera o relatório `relatorio_arquivos_faltando.xlsx` com os arquivos não encontrados.

*   `Retirada/gerador_feed_google_merchant.py` e `Trojan/gerador_feed_produtos_woocommerce.py`: Scripts idênticos que geram feeds de produtos para o Google Merchant Center. Eles buscam produtos em diferentes idiomas, formatam os dados conforme as especificações do Google e exportam um arquivo `.xlsx` e `.csv` para cada moeda configurada.

*   `Chatbot-whatsapp/`: Diretório que contém a solução de chatbot.
    *   `exportar_produtos_woocommerce.py`: Script preparatório que extrai informações dos produtos da loja e as salva em `produtos_base.txt`.
    *   `assistente_whatsapp.py`: Uma aplicação web em Flask que atua como o backend do chatbot. Recebe mensagens do WhatsApp via Twilio, processa-as com o Google Gemini (alimentado pela base de conhecimento) e envia as respostas.

## ⚙️ Como Usar

### 1. Dependências

Para executar os scripts deste projeto, você precisará instalar as seguintes bibliotecas Python. Recomenda-se o uso de um ambiente virtual (`venv`).

```bash
pip install requests pandas python-woocommerce flask python-dotenv google-generativeai twilio openpyxl
```

### 2. Configuração

A maioria dos scripts requer credenciais de API e URLs para funcionar.

*   **Credenciais WooCommerce:** Em cada script que se conecta à loja, substitua os placeholders `[CENSORED_...]` ou configure as variáveis de ambiente (`os.environ.get(...)`) com a URL do seu site, a Consumer Key e a Consumer Secret do WooCommerce.
*   **Chatbot:** Para o chatbot em `Chatbot-whatsapp/`, crie um arquivo `.env` ou defina variáveis de ambiente para `GEMINI_API_KEY`, `CHATBOT_NAME`, `COMPANY_NAME` e as credenciais do WooCommerce (`WOO_...`).
*   **Auditoria de Arquivos:** No arquivo `Produtos/auditoria_arquivos_woocommerce.py`, ajuste a variável `LOCAL_UPLOADS_BASE_PATH` para o caminho correto da sua pasta de uploads local.

### 3. Execução

*   **Scripts de linha de comando:**
    Execute os scripts diretamente pelo terminal.
    ```bash
    # Exemplo para gerar o relatório de downloads
    python gerar_relatorio_downloads_woocommerce.py

    # Exemplo para atualizar os preços (siga as instruções no terminal)
    python atualizar_precos_multi_moeda_woocommerce.py
    ```

*   **Chatbot:**
    1.  Primeiro, gere a base de conhecimento:
        ```bash
        cd Chatbot-whatsapp
        python exportar_produtos_woocommerce.py
        ```
    2.  Em seguida, inicie o servidor Flask. Este servidor precisa estar acessível publicamente (usando ngrok, por exemplo, durante o desenvolvimento) para que o webhook do Twilio funcione.
        ```bash
        python assistente_whatsapp.py
        ```