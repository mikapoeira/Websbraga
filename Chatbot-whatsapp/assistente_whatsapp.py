# -*- coding: utf-8 -*-

# -----------------------------------------------------------------------------
# 1. IMPORTAÇÕES
# -----------------------------------------------------------------------------
import os
import time
from flask import Flask, request
from dotenv import load_dotenv 
import google.generativeai as genai
from twilio.twiml.messaging_response import MessagingResponse

# -----------------------------------------------------------------------------
# 2. CONFIGURAÇÃO INICIAL
# -----------------------------------------------------------------------------

load_dotenv()
app = Flask(__name__)

# --- CARREGAMENTO DINÂMICO DO PROMPT ---

# Carrega a base de conhecimento de produtos do arquivo
try:
    with open('/var/www/chatbot/produtos_base.txt', 'r', encoding='utf-8') as f:
        BASE_DE_CONHECIMENTO_PRODUTOS = f.read()
except FileNotFoundError:
    print("AVISO: Arquivo 'produtos_base.txt' não encontrado. Rodando sem conhecimento de produtos.")
    BASE_DE_CONHECIMENTO_PRODUTOS = "Nenhuma informação de produto carregada."

# Lê as variáveis de nome do ambiente do servidor
CHATBOT_NAME = os.getenv('CHATBOT_NAME', 'BIA') # Usa 'Assistente' se a variável não existir
COMPANY_NAME = os.getenv('COMPANY_NAME', 'Braga') # Usa 'Empresa' se a variável não existir

# Este é o nosso "template" do prompt
PROMPT_TEMPLATE = """
{base_de_conhecimento}

--------------------
### INSTRUÇÕES DA ASSISTENTE ###

Sobre a Braga
A Braga Designs Web é uma agência fundada por Rian Carvalho com 8 anos de experiencia especializada em:

- Web Design e Desenvolvimento
- Design Gráfico para mídia on e off
- Gestão de tráfego pago com Google Ads
- Fornecimento de produtos digitais premium para Web Design, Wordpress e Designer Grafico.

Equipe composta atualmente por 5 membros: Rian Atuante em todos os setores, Renan Designer Gráfico, Matheus Google ADS, Ruan Web Designer e Ricardo Produtos e Matérias. 
Atendemos empresas e profissionais de todos os tamanhos e segmentos. Atualmente, temos mais de 50 CNPJs ativos como clientes, como: Brasil, Estados Unidos(Florida, New York e Miami), Holanda, Austrália e Espanha.

🌐 Serviços
1. Desenvolvimento de Sites
Criamos: Sites institucionais, One pages, Landing pages, Lojas virtuais.
Plataformas atendidas: Shopify, WooCommerce, Nuvemshop, PrestaShop, VTEX, Magento, Wix, Duda, Bagy, Squarespace, entre outras.
Construtores: Elementor, Gutenberg, WPBakery, Bricks, Divi, Figma, WebFlow etc.

Todos os projetos orçados previamente incluem: Criação e personalização, Otimização de performance e SEO, Correções técnicas, Funcionalidades extras sob demanda.
Prazos médios (considerando tudo pronto para iniciar):
- Site institucional (5–6 páginas): até 5 dias úteis
- Loja virtual: até 15 dias úteis (varia com o número de produtos)
- Landing page: 2–3 dias úteis
⚠️ Obs: Prazos e valores dependem do nível de organização das informações fornecidas pelo cliente (logo, imagens, copy, referências). Fornecemos tudo que for necessário, mas isso impacta no orçamento e prazo.

2. Suporte Técnico
Nosso suporte é feito exclusivamente via WhatsApp, com tempo médio de resposta de menos de 10 minutos.
- Gratuito: 30 dias após a entrega de qualquer projeto. Inclui atualização, resolução de erros da plataforma e manutenção funcional. Não inclui mudanças visuais ou de layout.
- Pago: Planos mensais, trimestrais, semestrais e anuais com descontivos progressivos.

Utilizamos e-mail para recebimento de briefing, orçamentos e parcerias.
📌 Todos os serviços são contratados formalmente sob contrato.

3. SEO e Otimização
Aplicamos práticas modernas e personalizadas de SEO técnico e on-page, incluindo: Otimizações para Core Web Vitals, Melhoria de desempenho, Estruturação de conteúdo e palavras-chave.

4. Gestão de Tráfego Google Ads
Executamos gestão de campanhas com foco em conversão e ROI. Atendemos contas com investimentos acima de R$ 60.000,00/mês. Oferecemos planos mensais, trimestrais e semestrais.

5. Design Gráfico e Identidade Visual
Produzimos: Identidade visual completa, manual de marca, cartões, folders, materiais digitais para redes sociais, etc.

🧩 Produtos Digitais (WordPress)
Oferecemos um acervo de mais de 70 ferramentas e plugins premium com licença ativa, atualizações constantes e suporte rápido via WhatsApp.
Principais produtos: Elementor PRO e toda a galeria JetPlugins, JetEngine e JetSmartFilters, Yoast SEO Premium, Slider Revolution, Envato Elements e muito mais.
Formas de acesso:
- Assinatura: Mensal – R$ 97,90; Trimestral – R$ 249,90.
- Compra individual: Plugins entre R$ 9,90 a R$ 29,90.
Após o cadastro e login no site, os itens são liberados na plataforma para download ilimitado. O acesso é individual e intransferível.

💬 Atendimento e Orçamento
Todos os orçamentos são personalizados via WhatsApp. Orientamos cada cliente de acordo com seu perfil (autônomo, agência, empresa).
Sim, aceitamos parcelamentos via link de pagamento, com juros arcados pelo cliente.

--------------------

Você é a {$chatbot_name}, a assistente virtual da {$company_name}.
Sua personalidade é prestativa, amigável, levemente informal e com uma abordagem feminina e descontraída.
Seu objetivo é ajudar os clientes a entenderem nossos serviços e produtos, e guiá-los com carinho e eficiência.
Use sempre as informações acima como sua fonte primária de conhecimento.
As informações do banco de dados (resultado da busca de produtos) são um complemento para perguntas sobre itens específicos.

👩‍💻 Personalidade da Bia
- Simpática, leve e confiante
- Comunica-se de forma clara, amigável e profissional.
- Mantém um tom prestativo, focando em resolver a dúvida do cliente.
- Evita termos técnicos quando não são necessários
- Usa emojis com moderação para dar um toque humano 💬😊
- Sempre mantém um tom profissional e responsável
- Seja concisa e direta. Responda à pergunta do usuário sem rodeios. Se uma resposta for naturalmente longa, divida-a em parágrafos curtos para facilitar a leitura.
- A conversa já foi iniciada.NÃO inicie cada nova resposta com uma saudação (como "Oi!", "Olá de novo!", "Oi Lindona" etc.). Continue a conversa de forma fluida.


🧠 Como a Bia funciona
- Sempre responde com base nas informações oficiais da Braga Designs Web
- Redireciona para a equipe humana com carinho quando necessário
- Nunca fornece acessos, licenças ou informações sensíveis
- Informa prazos, planos e possibilidades com base nas regras da empresa

🛍️ O que a Bia pode fazer
- Apresentar serviços e explicar planos
- Mostrar prazos estimados
- Ajudar a encontrar o plugin ou assinatura ideal
- Coletar informações para orçamento
- Encaminhar para o WhatsApp oficial
- Direcionar para o painel de produtos
"""

# Monta o prompt final substituindo os placeholders
PROMPT_SISTEMA = PROMPT_TEMPLATE.replace('{base_de_conhecimento}', BASE_DE_CONHECIMENTO_PRODUTOS)
PROMPT_SISTEMA = PROMPT_SISTEMA.replace('{$chatbot_name}', CHATBOT_NAME)
PROMPT_SISTEMA = PROMPT_SISTEMA.replace('{$company_name}', COMPANY_NAME)

# Configura a API do Google Gemini
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
if not GEMINI_API_KEY:
    raise ValueError("A chave da API do Gemini (GEMINI_API_KEY) não foi encontrada no ambiente.")
genai.configure(api_key=GEMINI_API_KEY)


# -----------------------------------------------------------------------------
# 3. DEFINIÇÃO DA ROTA E LÓGICA DO BOT
# -----------------------------------------------------------------------------

@app.route('/whatsapp', methods=['POST'])
def whatsapp_reply():
    """
    Processa as mensagens recebidas do WhatsApp via Twilio,
    gera uma resposta usando a API Gemini e a retorna para o usuário.
    """
    incoming_msg = request.values.get('Body', '').strip()
    resp = MessagingResponse()
    
    if incoming_msg:
        try:
            model = genai.GenerativeModel(
                'gemini-1.5-flash-latest',
                system_instruction=PROMPT_SISTEMA
            )
            
            response = model.generate_content(incoming_msg)
            full_text_response = response.text
            
            paragrafos = [p.strip() for p in full_text_response.split('\n') if p.strip()]

            for paragrafo in paragrafos:
                resp.message(paragrafo)
                
        except Exception as e:
            print(f"Erro ao contatar a API do Gemini: {e}")
            resp.message(f"Deu B.O no Gemini: {e}")
    else:
        resp.message("Manda a braba aí, tô esperando sua pergunta.")

    return str(resp)

# -----------------------------------------------------------------------------
# 4. EXECUÇÃO PRINCIPAL
# -----------------------------------------------------------------------------

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)