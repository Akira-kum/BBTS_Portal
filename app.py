# --- Importações de Módulos ---
from flask import Flask, render_template, request, jsonify, send_file  # Framework web e funções auxiliares.
from flask_cors import CORS  # Para habilitar CORS
from main import *  # Importa as funções de negócio (ex: procurar_licitacoes, gerar_relatorio_ia).
import re  # Módulo para trabalhar com Expressões Regulares (Regex) para extração de dados.
from dotenv import load_dotenv  # Carrega variáveis de ambiente de um arquivo .env.
import os  # Módulo para interagir com o sistema operacional (usado para pegar a API key).
import mysql.connector #conexao com o banco
from mysql.connector import Error
import html  # Para escapar caracteres HTML e prevenir XSS
import subprocess  # Para executar scripts externos
import time  # Para gerenciar timestamps
from pathlib import Path  # Para manipulação de caminhos

# Configuração do banco
db_config = {
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'host': os.getenv('DB_HOST', 'localhost'), # Aqui é o pulo do gato
    'database': os.getenv('DB_DATABASE', 'cadastro')
}

def get_db_connection():
    """
    Cria uma conexão segura com o banco de dados.
    Retorna a conexão ou None em caso de erro.
    """
    try:
        conn = mysql.connector.connect(**db_config)
        return conn
    except Error as e:
        print(f"Erro ao conectar ao banco de dados: {e}")
        return None

def sanitize_input(input_str, max_length=255):
    """
    Sanitiza entrada do usuário para prevenir SQL Injection e XSS.
    Remove caracteres perigosos e limita o tamanho.
    """
    if not input_str:
        return ""
    
    # Remove caracteres nulos
    sanitized = input_str.replace('\x00', '')
    
    # Escapa HTML para prevenir XSS
    sanitized = html.escape(sanitized)
    
    # Limita o tamanho
    sanitized = sanitized[:max_length]
    
    return sanitized.strip()

def validate_cnpj(cnpj):
    """
    Valida se o CNPJ contém apenas números após remoção da formatação.
    Retorna o CNPJ limpo ou None se inválido.
    """
    if not cnpj:
        return None
    
    # Remove todos os caracteres não numéricos
    cnpj_limpo = re.sub(r'\D', '', cnpj)
    
    # Verifica se tem apenas dígitos e tamanho correto
    if cnpj_limpo.isdigit() and len(cnpj_limpo) == 14:
        return cnpj_limpo
    
    return None

# --- Configuração da Aplicação Flask ---
app = Flask(__name__)
CORS(app)  # Habilita CORS para todas as rotas

# --- Definição das Rotas (Endpoints) ---

@app.route('/')
def index():
    """
    Rota principal da aplicação.
    Serve o arquivo 'index.html', que é a interface do usuário (frontend).
    """
    return render_template('index.html')


@app.route('/cadastro-fornecedor.html')
def pagina_cadastro_fornecedor():
    """
    Rota para a página de cadastro de fornecedor.
    """
    return render_template('cadastro-fornecedor.html')


@app.route('/buscar-produto.html')
def pagina_buscar_produto():
    """
    Rota para a página de busca de produto.
    """
    return render_template('buscar-produto.html')


@app.route('/executar-automacao', methods=['POST'])
def executar():
    """
    Endpoint para buscar licitações e formatá-las.
    Recebe filtros via JSON, busca os dados brutos e os estrutura em um formato limpo.
    """
    # Validação para garantir que a requisição contém JSON.
    if not request.is_json:
        return jsonify({'erro': 'Tipo de conteúdo inválido. Esperado application/json'}), 415

    # Extração segura dos dados enviados pelo frontend.
    dados_requisicao = request.get_json()
    palavra_chave = dados_requisicao.get('palavra_chave', '')
    filtro_presencial = dados_requisicao.get('filtro_presencial', False)
    filtro_eletronico = dados_requisicao.get('filtro_eletronico', False)
    uf = dados_requisicao.get('uf', '')

    # Chama a função principal que realiza a busca (web scraping ou consulta a API).
    dados_brutos = procurar_licitacoes(palavra_chave, filtro_presencial, filtro_eletronico , uf)

    # Processa e estrutura os dados brutos.
    lista_formatada = []
    for item in dados_brutos:
        # Utiliza Regex para extrair as informações de um texto não estruturado.
        match = re.search(
            r"Edital nº (.*?)\nId contratação PNCP:\n(.*?)\nModalidade da Contratação:\n(.*?)\nÚltima Atualização:\n(.*?)\nÓrgão:\n(.*?)\nLocal:\n(.*?)\nObjeto:\n(.*)",
            item
        )
        if match:
            # Se a extração for bem-sucedida, cria um dicionário estruturado.
            edital, id_pncp, modalidade, atualizacao, orgao, local, objeto = match.groups()
            lista_formatada.append({
                "edital": edital.strip(),
                "id_pncp": id_pncp.strip(),
                "modalidade": modalidade.strip(),
                "atualizacao": atualizacao.strip(),
                "orgao": orgao.strip(),
                "local": local.strip(),
                "objeto": objeto.strip()
            })
    # Verifica se a lista está vazia e retorna uma mensagem personalizada.
    if not lista_formatada:
        return jsonify({'mensagem': 'Nenhuma licitação encontrada com esse filtro.'}), 200

    # Retorna a lista de licitações formatadas como resposta JSON para o frontend.
    return jsonify({'resultado': lista_formatada})


@app.route('/executar-recomendacao-ia', methods=['POST'])
def relatorio_ia():
    """
    Endpoint que utiliza uma IA generativa para criar um relatório sobre as licitações encontradas.
    Inclui tratamento de erros robusto para a chamada da API externa.
    """
    # Validação do tipo de conteúdo.
    if not request.is_json:
        return jsonify({'erro': 'Tipo de conteúdo inválido. Esperado application/json'}), 415

    try:
        # Coleta dos filtros e busca das licitações.
        dados_requisicao = request.get_json()
        palavra_chave = dados_requisicao.get('palavra_chave', '')
        filtro_presencial = dados_requisicao.get('filtro_presencial', False)
        filtro_eletronico = dados_requisicao.get('filtro_eletronico', False)
        uf = dados_requisicao.get('uf', '')
        dados = procurar_licitacoes(palavra_chave, filtro_presencial, filtro_eletronico,uf)

        # Carrega a API Key de forma segura a partir das variáveis de ambiente.
        load_dotenv(dotenv_path=".env")
        api_key = os.getenv("API_KEY")

        # Chama a função que interage com a API de IA para gerar o relatório.
        relatorio = gerar_relatorio_ia(api_key, dados)

        # Retorna o relatório gerado pela IA.
        return jsonify({'resultado': relatorio})

    except Exception as e:
        print(f"Erro inesperado: {e}")
        return jsonify({'erro': 'Ocorreu um erro interno no servidor.'}), 500


@app.route('/filtrar-licitacoes', methods=['POST'])
def filtrar_licitacoes():
    """
    Endpoint dedicado a uma filtragem mais específica dos dados.
    Busca todas as licitações e, em seguida, aplica um filtro adicional no backend.
    """
    if not request.is_json:
        return jsonify({'erro': 'Tipo de conteúdo inválido. Esperado application/json'}), 415

    # Extrai os dados da requisição.
    dados = request.get_json()
    palavra_chave = dados.get('palavra_chave', '')
    modalidade_filtro = dados.get('modalidade', '').lower()
    filtro_presencial = dados.get('filtro_presencial', False)
    filtro_eletronico = dados.get('filtro_eletronico', False)
    uf = dados.get('uf', '')

    # Busca a lista completa de licitações.
    todas_licitacoes = procurar_licitacoes(palavra_chave, filtro_presencial, filtro_eletronico)

    # Processa e filtra a lista no backend.
    resultado_filtrado = []
    for item in todas_licitacoes:
        match = re.search(
            r"Edital nº (.*?)\nId contratação PNCP:\n(.*?)\nModalidade da Contratação:\n(.*?)\nÚltima Atualização:\n(.*?)\nÓrgão:\n(.*?)\nLocal:\n(.*?)\nObjeto:\n(.*)",
            item
        )
        if match:
            # Extrai os dados da licitação atual.
            edital, id_pncp, modalidade_item, atualizacao, orgao, local, objeto = match.groups()

            # Condição de filtro: verifica se o texto do filtro de modalidade está contido na modalidade do item.
            if modalidade_filtro in modalidade_item.lower():
                resultado_filtrado.append({
                    "edital": edital.strip(),
                    "id_pncp": id_pncp.strip(),
                    "modalidade": modalidade_item.strip(),
                    "atualizacao": atualizacao.strip(),
                    "orgao": orgao.strip(),
                    "local": local.strip(),
                    "objeto": objeto.strip()
                })

    # Retorna a lista já filtrada para o frontend.
    return jsonify({'resultado': resultado_filtrado})

# cadastro de novos fornecedores
@app.route('/cadastro-fornecedor', methods=['POST'])
def cadastro_fornecedor():
    """
    Rota para cadastro de fornecedor.
    Recebe nome, CNPJ, email e telefone via JSON.
    Faz validação básica e salva no banco de dados.
    """
    if not request.is_json:
        return jsonify({'erro': 'Tipo de conteúdo inválido. Esperado application/json'}), 415
    
    # Atribuindo os dados para as variáveis
    dados = request.get_json()
    
    # Sanitiza todas as entradas
    nome = sanitize_input(dados.get('nome', ''), max_length=255)
    cnpj = sanitize_input(dados.get('cnpj', ''), max_length=18)
    email = sanitize_input(dados.get('email', ''), max_length=255)
    telefone = sanitize_input(dados.get('telefone', ''), max_length=20)

    # Validações básicas
    if not nome or len(nome) < 2:
        return jsonify({'erro': 'Nome da empresa é obrigatório e deve ter pelo menos 2 caracteres.'}), 400
    
    if not cnpj:
        return jsonify({'erro': 'CNPJ é obrigatório.'}), 400
    
    # Valida CNPJ usando função segura
    cnpj_validado = validate_cnpj(cnpj)
    if not cnpj_validado:
        return jsonify({'erro': 'CNPJ inválido. Deve conter exatamente 14 dígitos numéricos.'}), 400
    
    # Validação de email mais rigorosa
    if not email or '@' not in email or '.' not in email.split('@')[-1]:
        return jsonify({'erro': 'E-mail inválido. Use um formato válido como: exemplo@dominio.com'}), 400
    
    if not telefone or len(telefone) < 8:
        return jsonify({'erro': 'Telefone é obrigatório e deve ter pelo menos 8 caracteres.'}), 400

    # Salva no banco usando prepared statements (proteção contra SQL Injection)
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({'erro': 'Erro ao conectar ao banco de dados.'}), 500
            
        cursor = conn.cursor()
        
        # Verifica se CNPJ já existe (prepared statement)
        cursor.execute("SELECT id FROM fornecedores WHERE cnpj = %s", (cnpj,))
        if cursor.fetchone():
            cursor.close()
            conn.close()
            return jsonify({'erro': 'CNPJ já cadastrado no sistema.'}), 400
        
        # INSERT com prepared statement (proteção contra SQL Injection)
        sql = """
            INSERT INTO fornecedores (nome, cnpj, email, telefone)
            VALUES (%s, %s, %s, %s)
        """
        cursor.execute(sql, (nome, cnpj, email, telefone))
        conn.commit()
        fornecedor_id = cursor.lastrowid
        cursor.close()
        conn.close()
        return jsonify({'mensagem': 'Fornecedor cadastrado com sucesso!', 'id': fornecedor_id}), 201
    except Error as e:
        print(f"Erro ao salvar no banco: {e}")
        return jsonify({'erro': 'Erro ao salvar no banco de dados.'}), 500
    except Exception as e:
        print(f"Erro inesperado: {e}")
        return jsonify({'erro': 'Erro interno do servidor.'}), 500


#Listar fornecedores cadastrados
@app.route('/fornecedores', methods=['GET'])
def listar_fornecedores():
    """
    Lista todos os fornecedores cadastrados.
    Não requer parâmetros de entrada, portanto não há risco de SQL Injection.
    """
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({'erro': 'Erro ao conectar ao banco de dados.'}), 500
            
        cursor = conn.cursor(dictionary=True)
        # Query sem parâmetros externos - segura
        cursor.execute("SELECT id, nome, cnpj, email, telefone, data_cadastro FROM fornecedores ORDER BY nome")
        fornecedores = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify({'fornecedores': fornecedores}), 200
    except Error as e:
        print(f"Erro ao consultar fornecedores: {e}")
        return jsonify({'erro': 'Erro ao consultar fornecedores.'}), 500
    except Exception as e:
        print(f"Erro inesperado: {e}")
        return jsonify({'erro': 'Erro interno do servidor.'}), 500


# Buscar fornecedores por CNPJ ou Nome
@app.route('/buscar-fornecedor', methods=['POST'])
def buscar_fornecedor():
    """
    Rota para buscar fornecedores por CNPJ ou Nome.
    Recebe um termo de busca e retorna os fornecedores que correspondem.
    """
    if not request.is_json:
        return jsonify({'erro': 'Tipo de conteúdo inválido. Esperado application/json'}), 415
    
    dados = request.get_json()
    termo_busca_original = dados.get('termo_busca', '').strip()
    
    # Sanitiza a entrada
    termo_busca = sanitize_input(termo_busca_original, max_length=100)
    
    if not termo_busca:
        return jsonify({'erro': 'Termo de busca é obrigatório.'}), 400
    
    # Limite de caracteres para prevenir DoS
    if len(termo_busca) > 100:
        return jsonify({'erro': 'Termo de busca muito longo. Máximo 100 caracteres.'}), 400
    
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({'erro': 'Erro ao conectar ao banco de dados.'}), 500
            
        cursor = conn.cursor(dictionary=True)
        
        # Remove caracteres especiais para busca por CNPJ
        # Usa regex seguro - apenas mantém dígitos
        termo_limpo = re.sub(r'\D', '', termo_busca)
        
        # Validação: termo_limpo deve conter apenas dígitos
        if termo_limpo and not termo_limpo.isdigit():
            cursor.close()
            conn.close()
            return jsonify({'erro': 'Termo de busca inválido.'}), 400
        
        print(f"Termo de busca sanitizado: '{termo_busca}'")
        print(f"Termo limpo (apenas números): '{termo_limpo}'")
        print(f"Tamanho do termo limpo: {len(termo_limpo)}")
        
        # Decide o tipo de busca baseado no conteúdo
        # Se tiver QUALQUER número, considera como busca por CNPJ
        # Se for apenas texto (sem números), busca por nome
        if termo_limpo:  # Se tem algum número
            # Validação adicional: CNPJ deve ter no máximo 14 dígitos
            if len(termo_limpo) > 14:
                cursor.close()
                conn.close()
                return jsonify({'erro': 'CNPJ inválido. Máximo 14 dígitos.'}), 400
            
            print(f"Buscando por CNPJ com termo limpo: '{termo_limpo}'")
            
            # Se tiver 14 dígitos, busca exata. Caso contrário, busca parcial
            if len(termo_limpo) == 14:
                # Prepared statement - proteção contra SQL Injection
                sql = """
                    SELECT id, nome, cnpj, email, telefone, data_cadastro 
                    FROM fornecedores 
                    WHERE REPLACE(REPLACE(REPLACE(cnpj, '.', ''), '/', ''), '-', '') = %s
                    ORDER BY nome
                """
                cursor.execute(sql, (termo_limpo,))
                print(f"Busca EXATA por CNPJ: {termo_limpo}")
            else:
                # Prepared statement com LIKE - termo já foi sanitizado
                sql = """
                    SELECT id, nome, cnpj, email, telefone, data_cadastro 
                    FROM fornecedores 
                    WHERE REPLACE(REPLACE(REPLACE(cnpj, '.', ''), '/', ''), '-', '') LIKE %s
                    ORDER BY nome
                """
                # Escapa caracteres especiais do LIKE
                termo_like = termo_limpo.replace('%', '\\%').replace('_', '\\_')
                cursor.execute(sql, (f'%{termo_like}%',))
                print(f"Busca PARCIAL por CNPJ: %{termo_like}%")
        else:
            # Busca por nome (apenas texto, sem números)
            if len(termo_busca) < 2:
                cursor.close()
                conn.close()
                return jsonify({'mensagem': 'Digite pelo menos 2 caracteres para buscar por nome.', 'fornecedores': []}), 200
            
            # Validação: não permitir caracteres especiais SQL perigosos
            caracteres_perigosos = [';', '--', '/*', '*/', 'xp_', 'sp_', 'exec', 'execute', 'drop', 'delete', 'insert', 'update', 'union', 'select']
            termo_lower = termo_busca.lower()
            if any(char in termo_lower for char in caracteres_perigosos):
                cursor.close()
                conn.close()
                return jsonify({'erro': 'Termo de busca contém caracteres não permitidos.'}), 400
            
            print(f"Buscando por nome com termo: '{termo_busca}'")
            
            # Prepared statement - proteção contra SQL Injection
            sql = """
                SELECT id, nome, cnpj, email, telefone, data_cadastro 
                FROM fornecedores 
                WHERE nome LIKE %s
                ORDER BY nome
                LIMIT 100
            """
            # Escapa caracteres especiais do LIKE
            termo_like = termo_busca.replace('%', '\\%').replace('_', '\\_')
            cursor.execute(sql, (f'%{termo_like}%',))
        
        fornecedores = cursor.fetchall()
        print(f"Fornecedores encontrados: {len(fornecedores)}")
        if fornecedores:
            for f in fornecedores:
                print(f"  - {f['nome']} | CNPJ: {f['cnpj']}")
        
        cursor.close()
        conn.close()
        
        if not fornecedores:
            return jsonify({'mensagem': 'Nenhum fornecedor encontrado.', 'fornecedores': []}), 200
        
        return jsonify({'fornecedores': fornecedores}), 200
        
    except Error as e:
        print(f"Erro ao buscar fornecedor: {e}")
        return jsonify({'erro': 'Erro ao buscar no banco de dados.'}), 500
    except Exception as e:
        print(f"Erro inesperado: {e}")
        return jsonify({'erro': 'Erro interno do servidor.'}), 500


@app.route('/scraping-produto', methods=['POST'])
def scraping_produto():
    """
    Rota para executar scraping de produtos no KaBuM.
    Recebe o nome do produto, executa o scraping e retorna o PDF gerado.
    """
    if not request.is_json:
        return jsonify({'erro': 'Tipo de conteúdo inválido. Esperado application/json'}), 415
    
    try:
        dados = request.get_json()
        produto = sanitize_input(dados.get('produto', ''), max_length=100)
        
        if not produto or len(produto) < 2:
            return jsonify({'erro': 'Nome do produto deve ter pelo menos 2 caracteres.'}), 400
        
        # Validação de caracteres perigosos
        if any(char in produto for char in [';', '&', '|', '`', '$', '(', ')']):
            return jsonify({'erro': 'Nome do produto contém caracteres não permitidos.'}), 400
        
        # Gera nome único para o PDF
        timestamp = int(time.time())
        pdf_filename = f"relatorio_{produto.replace(' ', '_')}_{timestamp}.pdf"
        
        # Caminho do script de scraping
        scraping_dir = Path(__file__).parent / 'SCRAPING-BBTS'
        script_path = scraping_dir / 'scraping_kabum.py'
        pdf_path = scraping_dir / pdf_filename
        
        if not script_path.exists():
            return jsonify({'erro': 'Script de scraping não encontrado.'}), 500
        
        print(f"[INFO] Iniciando scraping para: {produto}")
        print(f"[INFO] PDF será salvo em: {pdf_path}")
        
        # Executa o script de scraping
        result = subprocess.run(
            ['python3', str(script_path), produto, pdf_filename],
            cwd=str(scraping_dir),
            capture_output=True,
            text=True,
            timeout=300  # 5 minutos timeout
        )
        
        if result.returncode != 0:
            print(f"[ERRO] Scraping falhou: {result.stderr}")
            return jsonify({'erro': 'Erro ao executar scraping. Tente novamente.'}), 500
        
        # Verifica se o PDF foi gerado
        if not pdf_path.exists():
            print(f"[ERRO] PDF não foi gerado: {pdf_path}")
            return jsonify({'erro': 'PDF não foi gerado. Verifique se há produtos disponíveis.'}), 500
        
        print(f"[INFO] Scraping concluído com sucesso! PDF: {pdf_filename}")
        
        # Retorna o PDF
        return send_file(
            pdf_path,
            mimetype='application/pdf',
            as_attachment=False,
            download_name=pdf_filename
        )
        
    except subprocess.TimeoutExpired:
        print("[ERRO] Timeout ao executar scraping")
        return jsonify({'erro': 'Tempo de execução excedido. Tente com um termo mais específico.'}), 504
    except Exception as e:
        print(f"[ERRO] Erro inesperado no scraping: {e}")
        return jsonify({'erro': 'Erro interno do servidor.'}), 500


# --- Ponto de Entrada da Aplicação ---
if __name__ == '__main__':
    """
    Este bloco garante que o servidor Flask só será executado
    quando o script for chamado diretamente.
    """
    # Inicia o servidor em modo de depuração (debug=True),
    # que oferece recarregamento automático e páginas de erro detalhadas durante o desenvolvimento.
    app.run(host='0.0.0.0', port=5001, debug=True)