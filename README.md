# 🏛️ Portal de Licitações Inteligente - BBTS

## 📖 Visão Geral

Portal web completo desenvolvido para **simplificar e automatizar o processo de busca e análise de licitações** no Portal Nacional de Contratações Públicas (PNCP), com sistema integrado de **cadastro e busca de fornecedores**.

A ferramenta utiliza automação web para coletar dados em tempo real, aplica filtros personalizados e emprega a **API Generativa do Google (Gemini)** para realizar análise inteligente das oportunidades encontradas. Além disso, oferece um sistema completo de gerenciamento de fornecedores com banco de dados MySQL e proteções avançadas de segurança.

Este projeto foi iniciado como parte de uma colaboração acadêmica entre a **Universidade Católica de Brasília (UCB)** e a **BBTS**.

---

## ✨ Funcionalidades Principais

### 🔍 Módulo de Licitações

- **Interface Web Responsiva**: Design moderno e intuitivo para visualização de licitações
- **Busca Automatizada**: Navegação autônoma no portal PNCP com web scraping
- **Filtragem Avançada**: 
  - Busca por palavra-chave
  - Filtro por modalidade (Pregão Presencial/Eletrônico)
  - Filtro por UF (Estados)
- **Análise com IA**: Relatórios detalhados gerados pelo Google Gemini
- **Visualização em Cards**: Exibição organizada dos resultados

### 👥 Módulo de Fornecedores (NOVO!)

- **Cadastro de Fornecedores**:
  - Nome da empresa
  - CNPJ (com validação)
  - E-mail
  - Telefone
  - Validação em tempo real
  
- **Busca de Fornecedores**:
  - Busca por CNPJ (exata ou parcial)
  - Busca por nome da empresa
  - Resultados em tempo real
  - Interface intuitiva com cards

- **Banco de Dados MySQL**:
  - Armazenamento persistente
  - CNPJ único (sem duplicatas)
  - Data de cadastro automática

### 🔒 Segurança (NOVO!)

- **Proteção contra SQL Injection**:
  - Prepared Statements em todas as queries
  - Sanitização de inputs
  - Validação rigorosa de dados
  - Escape de caracteres especiais
  - Blacklist de comandos SQL perigosos
  
- **Proteção contra XSS**: HTML escaping em todas as entradas

- **Proteção contra DoS**: Limites de tamanho e quantidade de requisições

- **Validações Robustas**:
  - CNPJ (14 dígitos numéricos)
  - E-mail (formato válido)
  - Telefone (mínimo 8 caracteres)
  - Nome (mínimo 2 caracteres)

---

## ⚙️ Arquitetura e Tecnologias

### Stack Tecnológico

| Componente | Tecnologia |
|------------|------------|
| **Backend** | Python 3.9+, Flask |
| **Banco de Dados** | MySQL 8.0+ |
| **Automação Web** | Playwright |
| **Parsing HTML** | BeautifulSoup4 |
| **Inteligência Artificial** | Google Generative AI (Gemini) |
| **Frontend** | HTML5, CSS3, JavaScript (ES6+) |
| **Segurança** | Prepared Statements, Input Sanitization |
| **Validação** | Regex, Custom Validators |

### Arquitetura

```
┌─────────────────────────────────────────────┐
│           Frontend (HTML/CSS/JS)             │
│  - Interface de Licitações                   │
│  - Formulário de Cadastro                    │
│  - Busca de Fornecedores                     │
└────────────────┬────────────────────────────┘
                 │ HTTP/JSON
┌────────────────▼────────────────────────────┐
│         Backend API (Flask)                  │
│  ┌─────────────────────────────────────┐   │
│  │  Rotas de Licitações                │   │
│  │  - /executar-automacao              │   │
│  │  - /executar-recomendacao-ia        │   │
│  └─────────────────────────────────────┘   │
│  ┌─────────────────────────────────────┐   │
│  │  Rotas de Fornecedores              │   │
│  │  - /cadastro-fornecedor             │   │
│  │  - /buscar-fornecedor               │   │
│  │  - /fornecedores                    │   │
│  └─────────────────────────────────────┘   │
│  ┌─────────────────────────────────────┐   │
│  │  Camada de Segurança                │   │
│  │  - sanitize_input()                 │   │
│  │  - validate_cnpj()                  │   │
│  │  - SQL Injection Prevention         │   │
│  └─────────────────────────────────────┘   │
└────────────┬────────────┬───────────────────┘
             │            │
    ┌────────▼──────┐  ┌─▼──────────────┐
    │  MySQL DB     │  │  Google Gemini │
    │  - fornecedores│  │  API (IA)     │
    └───────────────┘  └────────────────┘
```

---

## 🚀 Configuração e Instalação

### 1. Pré-requisitos

- ✅ Python 3.9 ou superior
- ✅ MySQL 8.0 ou superior
- ✅ Chave de API do Google AI Studio (Gemini)
- ✅ Git (para clonar o repositório)

### 2. Instalação Passo a Passo

#### a. Clone o Repositório

```bash
git clone https://github.com/luan-sousaa/BBTS.git
cd BBTS
```

#### b. Crie e Ative um Ambiente Virtual

```bash
# Criar o ambiente
python -m venv venv

# Ativar no Windows
.\venv\Scripts\activate

# Ativar no macOS/Linux
source venv/bin/activate
```

#### c. Instale as Dependências Python

```bash
pip install -r requirements.txt
```

#### d. Instale os Navegadores do Playwright

```bash
playwright install
```

#### e. Configure o Banco de Dados MySQL

**Opção 1: Usando o script SQL**
```bash
mysql -u root -p < criar_tabela_fornecedores.sql
```

**Opção 2: Manualmente**
```sql
CREATE DATABASE IF NOT EXISTS cadastro;

USE cadastro;

CREATE TABLE IF NOT EXISTS fornecedores (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(255) NOT NULL,
    cnpj VARCHAR(18) NOT NULL,
    email VARCHAR(255) NOT NULL,
    telefone VARCHAR(20) NOT NULL,
    data_cadastro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY unique_cnpj (cnpj)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

#### f. Configure as Variáveis de Ambiente

Crie um arquivo `.env` na raiz do projeto:

```env
# API do Google Gemini
API_KEY=sua_chave_api_do_google_gemini

# Configurações do Banco de Dados (se necessário alterar)
DB_USER=root
DB_PASSWORD=sua_senha
DB_HOST=localhost
DB_DATABASE=cadastro
```

#### g. Configure o Banco no `app.py`

Verifique se as configurações estão corretas em `app.py`:

```python
db_config = {
    'user': 'root',
    'password': '',  # Adicione sua senha aqui
    'host': 'localhost',
    'database': 'cadastro'
}
```

---

## ▶️ Como Executar

### Iniciar o Servidor

```bash
# Opção 1: Usar Flask CLI (recomendado)
flask run

# Opção 2: Executar diretamente
python app.py
```

O servidor estará disponível em: **http://127.0.0.1:5000**

### Acessar a Aplicação

1. Abra seu navegador
2. Acesse: `http://localhost:5000`
3. Navegue pelas seções:
   - **Início**: Página principal
   - **Buscar**: Buscar licitações com filtros
   - **Destaques**: Últimas licitações
   - **Buscar Fornecedores**: Pesquisar fornecedores cadastrados
   - **Cadastro de Fornecedor**: Cadastrar novos fornecedores

---

## 🔌 API Endpoints

### Licitações

| Método | Endpoint | Descrição | Parâmetros |
|--------|----------|-----------|------------|
| `GET` | `/` | Página principal | - |
| `POST` | `/executar-automacao` | Busca licitações com filtros | `palavra_chave`, `filtro_presencial`, `filtro_eletronico`, `uf` |
| `POST` | `/executar-recomendacao-ia` | Análise com IA (Gemini) | `palavra_chave`, filtros |
| `POST` | `/filtrar-licitacoes` | Filtragem específica | `palavra_chave`, `modalidade` |

### Fornecedores

| Método | Endpoint | Descrição | Parâmetros |
|--------|----------|-----------|------------|
| `POST` | `/cadastro-fornecedor` | Cadastra novo fornecedor | `nome`, `cnpj`, `email`, `telefone` |
| `POST` | `/buscar-fornecedor` | Busca fornecedor por CNPJ ou nome | `termo_busca` |
| `GET` | `/fornecedores` | Lista todos os fornecedores | - |

### Exemplos de Requisições

#### Cadastrar Fornecedor

```json
POST /cadastro-fornecedor
Content-Type: application/json

{
  "nome": "Empresa Exemplo LTDA",
  "cnpj": "12.345.678/0001-90",
  "email": "contato@empresa.com",
  "telefone": "(61) 99999-9999"
}
```

**Resposta de Sucesso:**
```json
{
  "mensagem": "Fornecedor cadastrado com sucesso!",
  "id": 1
}
```

#### Buscar Fornecedor

```json
POST /buscar-fornecedor
Content-Type: application/json

{
  "termo_busca": "12.345.678/0001-90"
}
```

**Resposta:**
```json
{
  "fornecedores": [
    {
      "id": 1,
      "nome": "Empresa Exemplo LTDA",
      "cnpj": "12.345.678/0001-90",
      "email": "contato@empresa.com",
      "telefone": "(61) 99999-9999",
      "data_cadastro": "2025-11-09 10:30:00"
    }
  ]
}
```

---

## 🔒 Segurança

O sistema implementa **múltiplas camadas de proteção**:

### Proteção contra SQL Injection

- ✅ **Prepared Statements** em todas as queries
- ✅ **Sanitização** de todas as entradas
- ✅ **Validação** de tipos de dados
- ✅ **Escape** de caracteres especiais
- ✅ **Blacklist** de comandos SQL perigosos
- ✅ **Limites** de tamanho e quantidade

### Validações Implementadas

- ✅ CNPJ: Exatamente 14 dígitos numéricos
- ✅ E-mail: Formato válido com @ e domínio
- ✅ Telefone: Mínimo 8 caracteres
- ✅ Nome: Mínimo 2 caracteres
- ✅ Termo de busca: Máximo 100 caracteres

### Documentação de Segurança

Para mais detalhes sobre as proteções implementadas, consulte:

- 📄 **SEGURANCA_SQL.md** - Documentação completa das proteções
- 📄 **MELHORES_PRATICAS.md** - Guia para produção
- 🧪 **test_security.py** - Script de testes de segurança

### Executar Testes de Segurança

```bash
# Terminal 1: Inicie o Flask
flask run

# Terminal 2: Execute os testes
python3 test_security.py
```

---

## 📁 Estrutura do Projeto

```
BBTS/
├── app.py                      # Aplicação principal Flask
├── main.py                     # Lógica de negócio (web scraping)
├── app_secure.py              # Versão com segurança adicional
├── requirements.txt            # Dependências Python
├── .env                        # Variáveis de ambiente (não versionado)
├── Procfile                    # Configuração para deploy
├── README.md                   # Este arquivo
├── STRUCTURE.md               # Guia completo de estrutura
├── ORGANIZACAO_CONCLUIDA.md   # Resumo da reorganização
├── .gitignore                 # Arquivos ignorados pelo Git
│
├── docs/                      # 📚 Documentação
│   ├── README.md              # Índice da documentação
│   ├── SEGURANCA_SQL.md       # Proteção contra SQL Injection
│   ├── MELHORES_PRATICAS.md   # Guia de produção
│   └── INSTRUCOES_FORNECEDORES.md  # Manual do módulo de fornecedores
│
├── database/                  # 🗄️ Banco de Dados
│   ├── README.md              # Guia de gerenciamento do BD
│   └── criar_tabela_fornecedores.sql  # Script de criação
│
├── tests/                     # 🧪 Testes
│   ├── README.md              # Guia de testes
│   ├── __init__.py
│   ├── test_security.py       # Testes de SQL Injection
│   └── test_db.py             # Testes de banco de dados
│
├── src/                       # 📦 Código Fonte (cópia organizada)
│   ├── __init__.py
│   ├── app.py
│   └── main.py
│
├── static/                    # 🎨 Arquivos Estáticos
│   ├── style.css              # Estilos CSS
│   ├── script.js              # JavaScript do frontend
│   └── image/                 # Imagens
│
└── templates/                 # 🖼️ Templates HTML
    ├── index.html             # Página principal (substituída por teste.html)
    └── teste.html             # Página original de testes
```

---

## 🎯 Funcionalidades Detalhadas

### 1. Busca de Licitações

- **Filtros disponíveis:**
  - Palavra-chave (ex: "Informática", "AWS", "Microsoft")
  - Modalidade (Pregão Presencial/Eletrônico)
  - UF (Todos os estados brasileiros)

- **Visualização:**
  - Cards organizados com informações completas
  - Número do edital
  - ID PNCP
  - Modalidade
  - Órgão
  - Local
  - Objeto da licitação

### 2. Análise com IA

- **Relatório completo gerado pelo Google Gemini:**
  - Resumo executivo
  - Oportunidades identificadas
  - Riscos e desafios
  - Recomendações estratégicas
  - Análise de viabilidade

### 3. Cadastro de Fornecedores

- **Campos:**
  - Nome da empresa
  - CNPJ (formatado: 00.000.000/0001-00)
  - E-mail
  - Telefone

- **Validações:**
  - CNPJ único (sem duplicatas)
  - E-mail válido
  - Feedback visual em tempo real

### 4. Busca de Fornecedores

- **Tipos de busca:**
  - Por CNPJ completo (busca exata)
  - Por CNPJ parcial (busca parcial)
  - Por nome da empresa (busca parcial)

- **Resultados:**
  - Cards com informações completas
  - Data de cadastro
  - Status do fornecedor

---

## 🧪 Testes

### Testes de Segurança

```bash
python3 test_security.py
```

Testa proteções contra:
- SQL Injection
- XSS (Cross-Site Scripting)
- Ataques de bypass
- Injeção via CNPJ, nome e e-mail

### Testes de Banco de Dados

```bash
python3 test_db.py
```

Verifica:
- Conexão com MySQL
- Estrutura da tabela
- Dados cadastrados

---

## 🛠️ Resolução de Problemas

### Erro: "ModuleNotFoundError: No module named 'mysql'"

```bash
pip install mysql-connector-python
```

### Erro: "Access denied for user 'root'@'localhost'"

Verifique a senha do MySQL em `app.py`:
```python
db_config = {
    'password': 'sua_senha_aqui'
}
```

### Erro: "Table 'cadastro.fornecedores' doesn't exist"

Execute o script SQL:
```bash
mysql -u root -p < criar_tabela_fornecedores.sql
```

### Erro de CORS

Se estiver acessando de outro domínio, instale:
```bash
pip install flask-cors
```

---

## 🐳 Rodando com Docker (Recomendado)

Você não precisa instalar Python ou Playwright localmente. A aplicação pode ser executada diretamente via Docker.

### Opção 1: Usando a Imagem Pronta (Docker Hub)

A imagem oficial está hospedada no Docker Hub: `lu4nd3v/bbts-web`.

1. Certifique-se de ter o **Docker** e **Docker Compose** instalados.
2. Crie um arquivo `docker-compose.yml` com o seguinte conteúdo:

```yaml
version: '3.8'

services:
  web:
    image: lu4nd3v/bbts-web:latest
    ports:
      - "5001:5001"
    environment:
      - DB_HOST=db
      - DB_USER=root
      - DB_PASSWORD=root
      - DB_DATABASE=cadastro
      - API_KEY=sua_chave_api_gemini_aqui  # <--- Coloque sua chave aqui
    depends_on:
      - db
    networks:
      - bbts-network

  db:
    image: mysql:8.0
    command: --default-authentication-plugin=mysql_native_password
    restart: always
    environment:
      MYSQL_ROOT_PASSWORD: root
      MYSQL_DATABASE: cadastro
    ports:
      - "3307:3306"
    volumes:
      - mysql_data:/var/lib/mysql
    networks:
      - bbts-network

volumes:
  mysql_data:

networks:
  bbts-network:
    driver: bridge
```

## 📊 Estatísticas do Projeto

- **Linhas de código Python:** ~500+
- **Linhas de código JavaScript:** ~200+
- **Linhas de código HTML/CSS:** ~1000+
- **Endpoints da API:** 7
- **Camadas de segurança:** 10+
- **Validações implementadas:** 15+

---

## 🤝 Contribuindo

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/MinhaFeature`)
3. Commit suas mudanças (`git commit -m 'Adiciona MinhaFeature'`)
4. Push para a branch (`git push origin feature/MinhaFeature`)
5. Abra um Pull Request

---

## 📝 Licença

Este projeto foi desenvolvido como parte de uma colaboração acadêmica entre UCB e BBTS.

---

## 👥 Autores

- **Luan Sousa** - [GitHub](https://github.com/luan-sousaa)
- **Universidade Católica de Brasília (UCB)**
- **BBTS**

---

## 🙏 Agradecimentos

- Google Gemini API
- Portal Nacional de Contratações Públicas (PNCP)
- Universidade Católica de Brasília
- BBTS

---

## 📞 Suporte

Para dúvidas ou problemas:
- 📧 Abra uma issue no GitHub
- 📖 Consulte a documentação em `/docs`
- 🔒 Para questões de segurança, veja `SEGURANCA_SQL.md`

---

## 💡 Melhorias Futuras

- [x] ~~Implementar banco de dados para fornecedores~~ ✅ **CONCLUÍDO**
- [x] ~~Adicionar sistema de busca de fornecedores~~ ✅ **CONCLUÍDO**
- [x] ~~Implementar proteção contra SQL Injection~~ ✅ **CONCLUÍDO**
- [ ] Adicionar autenticação JWT
- [ ] Implementar sistema de notificação por e-mail
- [ ] Criar dashboard analítico
- [ ] Adicionar exportação para Excel/PDF
- [ ] Implementar histórico de licitações
- [ ] Adicionar API de CEP para autocompletar endereços
- [ ] Criar sistema de favoritos
- [ ] Implementar busca avançada com múltiplos filtros

---

**Versão:** 2.0.0  
**Última Atualização:** 09/11/2025  
**Status:** 🟢 Em Desenvolvimento Ativo

