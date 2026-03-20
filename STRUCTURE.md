# 📁 Estrutura de Pastas do Projeto BBTS

## 📂 Organização do Projeto

```
BBTS/
│
├── 📄 README.md                 # Documentação principal do projeto
├── 📄 requirements.txt          # Dependências Python
├── 📄 Procfile                  # Configuração para deploy (Heroku)
├── 📄 .env                      # Variáveis de ambiente (não versionado)
├── 📄 app.py                    # Aplicação Flask principal
├── 📄 main.py                   # Lógica de web scraping
│
├── 📁 src/                      # Código fonte (cópias para referência)
│   ├── app.py                   # Cópia da aplicação principal
│   └── main.py                  # Cópia da lógica de scraping
│
├── 📁 static/                   # Arquivos estáticos (CSS, JS, imagens)
│   ├── style.css                # Estilos CSS
│   ├── script.js                # JavaScript do frontend
│   └── image/                   # Imagens e assets
│
├── 📁 templates/                # Templates HTML
│   ├── index.html               # Página principal
│   └── teste.html               # Página de testes
│
├── 📁 docs/                     # 📚 Documentação
│   ├── INSTRUCOES_FORNECEDORES.md    # Instruções de cadastro
│   ├── MELHORES_PRATICAS.md          # Guia de boas práticas
│   └── SEGURANCA_SQL.md              # Documentação de segurança
│
├── 📁 tests/                    # 🧪 Testes
│   ├── test_db.py               # Testes de banco de dados
│   └── test_security.py         # Testes de segurança
│
├── 📁 database/                 # 🗄️ Scripts de banco de dados
│   └── criar_tabela_fornecedores.sql # Script de criação de tabelas
│
└── 📁 .venv/                    # Ambiente virtual Python (não versionado)
```

---

## 📋 Descrição das Pastas

### 🔧 Raiz (`/`)
Contém os arquivos principais de execução e configuração do projeto.

**Arquivos importantes:**
- `app.py` - Aplicação Flask principal (executar este arquivo)
- `main.py` - Lógica de web scraping e automação
- `requirements.txt` - Todas as dependências do projeto
- `.env` - Variáveis de ambiente (criar manualmente)

### 💻 `src/`
Código fonte organizado (cópias para referência e organização).

### 🎨 `static/`
Arquivos estáticos servidos pelo Flask.

**Conteúdo:**
- `style.css` - Estilos da aplicação
- `script.js` - Lógica JavaScript do frontend
- `image/` - Imagens, ícones e assets

### 📄 `templates/`
Templates HTML renderizados pelo Flask.

**Conteúdo:**
- `index.html` - Interface principal do usuário
- `teste.html` - Página de testes e desenvolvimento

### 📚 `docs/`
Toda a documentação do projeto.

**Conteúdo:**
- `INSTRUCOES_FORNECEDORES.md` - Como usar o módulo de fornecedores
- `MELHORES_PRATICAS.md` - Guia de segurança e boas práticas
- `SEGURANCA_SQL.md` - Documentação das proteções implementadas

### 🧪 `tests/`
Scripts de teste automatizados.

**Conteúdo:**
- `test_db.py` - Testa conexão e estrutura do banco
- `test_security.py` - Testa proteções contra SQL Injection

**Como executar:**
```bash
python3 tests/test_security.py
python3 tests/test_db.py
```

### 🗄️ `database/`
Scripts SQL para criação e manutenção do banco de dados.

**Conteúdo:**
- `criar_tabela_fornecedores.sql` - Cria tabela de fornecedores

**Como executar:**
```bash
mysql -u root -p < database/criar_tabela_fornecedores.sql
```

---

## 🚀 Como Usar Esta Estrutura

### Executar a Aplicação
```bash
# A partir da raiz do projeto
python app.py
# ou
flask run
```

### Acessar Documentação
```bash
# Ver instruções de fornecedores
cat docs/INSTRUCOES_FORNECEDORES.md

# Ver práticas de segurança
cat docs/MELHORES_PRATICAS.md
```

### Executar Testes
```bash
# Testes de segurança
python3 tests/test_security.py

# Testes de banco
python3 tests/test_db.py
```

### Configurar Banco de Dados
```bash
# Criar tabelas
mysql -u root -p < database/criar_tabela_fornecedores.sql
```

---

## 📝 Boas Práticas

### ✅ O que fazer:
- Manter arquivos organizados nas pastas corretas
- Documentar mudanças no README.md
- Adicionar testes em `/tests`
- Manter scripts SQL em `/database`
- Atualizar documentação em `/docs`

### ❌ O que evitar:
- Não adicionar arquivos `.env` ao Git
- Não deixar arquivos soltos na raiz
- Não misturar código de teste com código de produção
- Não versionar a pasta `.venv/`

---

## 🔄 Migração de Arquivos

Se você tinha arquivos na raiz, eles foram organizados da seguinte forma:

| Arquivo Original | Nova Localização |
|-----------------|------------------|
| `INSTRUCOES_FORNECEDORES.md` | `docs/INSTRUCOES_FORNECEDORES.md` |
| `MELHORES_PRATICAS.md` | `docs/MELHORES_PRATICAS.md` |
| `SEGURANCA_SQL.md` | `docs/SEGURANCA_SQL.md` |
| `test_security.py` | `tests/test_security.py` |
| `test_db.py` | `tests/test_db.py` |
| `criar_tabela_fornecedores.sql` | `database/criar_tabela_fornecedores.sql` |

---

## 📦 Arquivos Não Versionados

Certifique-se de que seu `.gitignore` contém:

```
.env
.venv/
__pycache__/
*.pyc
.DS_Store
.idea/
```

---

**Última Atualização:** 09/11/2025
