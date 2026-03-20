# --- Importações de Módulos Essenciais ---
from playwright.sync_api import sync_playwright  # Biblioteca para automação e scraping de navegadores.
import time  # Módulo para adicionar pausas (waits) na execução.
from bs4 import BeautifulSoup  # Biblioteca para extrair dados de arquivos HTML e XML.
import google.generativeai as genai  # SDK do Google para interagir com a API Gemini.
from google.generativeai import types  # Tipos específicos do SDK do Google GenAI para configuração.
import re  # Módulo de Expressões Regulares (Regex) para manipulação e busca em strings.


# Nota: As importações de fpdf não são usadas neste trecho de código.
# from fpdf import FPDF
# from fpdf.enums import XPos, YPos


def procurar_licitacoes(palavra_chave: str, filtro_pregao_presencial: bool, filtro_pregao_eletronico: bool, uf: str):
    """
    Realiza uma busca automatizada no Portal Nacional de Contratações Públicas (PNCP).

    Esta função utiliza o Playwright para simular a interação de um usuário com o site,
    preenchendo filtros e extraindo os resultados da busca.

    Args:
        palavra_chave (str): O termo a ser buscado no portal.
        filtro_pregao_presencial (bool): Se True, ativa o filtro "Pregão - Presencial".
        filtro_pregao_eletronico (bool): Se True, ativa o filtro "Pregão - Eletrônico".

    Returns:
        list: Uma lista de strings, onde cada string contém o texto limpo de uma licitação encontrada.
    """
    # 'sync_playwright()' inicializa o contexto do Playwright.
    with sync_playwright() as p:
        # Inicia uma instância do navegador Chromium em modo 'headless' (sem interface gráfica visível).
        navegador = p.chromium.launch(headless=True, args=["--no-sandbox"])
        # Cria uma nova aba (página) no navegador.
        pagina = navegador.new_page()
        # Navega para a URL de busca de editais do PNCP.
        pagina.goto("https://pncp.gov.br/app/editais?q=&status=recebendo_proposta&pagina=1")

        # --- Interação com o Formulário de Busca ---

        # Preenche o campo de busca principal com a palavra-chave fornecida.
        pagina.fill('input[id="keyword"]', palavra_chave)
        # Clica no campo de seleção de modalidades para expandir as opções de filtro.
        # O seletor XPath é usado para encontrar o elemento de forma precisa.
        pagina.click('//*[@id="modalidades"]/div/div/div[2]/input')

        # Aplica os filtros de modalidade de forma condicional, com base nos parâmetros booleanos.
        if filtro_pregao_presencial:
            pagina.click('div[title="Pregão - Presencial"]')
        if filtro_pregao_eletronico:
            pagina.click('div[title="Pregão - Eletrônico"]')

        pagina.click('//*[@id="ufs"]/div/div/div[2]/input')
        if uf:
            pagina.click(f'div[title="{uf}"]')



        # Clica no botão "Pesquisar" para submeter o formulário com os filtros aplicados.
        pagina.click(
            '//*[@id="main-content"]/pncp-list/pncp-results-panel/pncp-tab-set/div/pncp-top-panel/div/div/div[3]/div[2]/button')

        # --- Extração e Limpeza dos Dados ---

        # Aguarda um tempo fixo (4 segundos) para que os resultados da busca sejam carregados na página.
        # Em cenários complexos, `pagina.wait_for_selector()` seria uma alternativa mais robusta.
        pagina.wait_for_timeout(4000)

        # Obtém o conteúdo HTML completo da página após o carregamento dos resultados.
        html = pagina.content()
        # Analisa (parse) o HTML usando o BeautifulSoup para facilitar a extração de dados.
        soup = BeautifulSoup(html, 'html.parser')

        licitacoes = []

        # Itera sobre todas as tags <a> (links), que contêm as informações das licitações.
        for formulario in soup.find_all('a'):
            # Extrai todo o texto da tag, usando '\n' como separador e removendo espaços em branco extras.
            texto = formulario.get_text(separator='\n', strip=True)
            # Remove caracteres nulos ('\x00') que podem causar problemas.
            texto = texto.replace('\x00', '')
            # Usa Regex para substituir múltiplas quebras de linha por apenas uma.
            texto = re.sub(r'\n+', '\n', texto)
            # Usa Regex para substituir múltiplos espaços em branco por apenas um.
            texto = re.sub(r'\s{2,}', ' ', texto)
            licitacoes.append(texto)
            navegador.close() #ao executar tudo fecha o navegador



        # O navegador é fechado automaticamente ao sair do bloco 'with sync_playwright()'.
        return licitacoes


import google.generativeai as genai

def gerar_relatorio_ia(api_key: str, dados_licitacoes: str) -> str:
    """
    Gera um relatório analítico sobre licitações usando a API Generativa do Google.

    Args:
        api_key (str): Chave de API para autenticação no serviço do Google GenAI.
        dados_licitacoes (str): Uma string contendo os dados brutos das licitações a serem analisadas.

    Returns:
        str: O relatório textual gerado pela IA.
    """
    # Configura a API com a chave fornecida
    genai.configure(api_key=api_key)

    # Define o modelo a ser usado
    model = genai.GenerativeModel("gemini-1.5-flash")  # Ou "gemini-pro" dependendo da sua conta

    # Define a instrução de sistema
    prompt = (
        "Você é um analista de licitações experiente, com profundo conhecimento em editais públicos, "
        "concorrências, pregões eletrônicos e processos administrativos. Sua tarefa é analisar os dados "
        "a seguir e gerar um relatório profissional e detalhado. O relatório deve conter:\n"
        "Resumo da licitação: tipo, número, órgão responsável e objeto.\n"
        "Análise dos requisitos: principais exigências técnicas e jurídicas.\n"
        "Riscos e oportunidades: o que pode impactar negativamente ou positivamente a participação da empresa.\n"
        "Conclusão e recomendação: se é viável participar da licitação, com justificativa.\n\n"
        f"Dados da licitação:\n{dados_licitacoes}"
    )

    # Gera o conteúdo
    response = model.generate_content(prompt)

    # Retorna o texto gerado
    return response.text
