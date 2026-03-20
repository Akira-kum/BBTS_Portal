# Instruções para Configurar o Cadastro de Fornecedores

## Passo 1: Criar o Banco de Dados

Execute o script SQL para criar o banco e a tabela:

```bash
mysql -u root -p < criar_tabela_fornecedores.sql
```

Ou acesse o MySQL e execute manualmente:

```sql
CREATE DATABASE IF NOT EXISTS cadastro_fornecedores;

USE cadastro_fornecedores;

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

## Passo 2: Verificar Configuração do Banco

No arquivo `app.py`, verifique se as configurações do banco estão corretas:

```python
db_config = {
    'user': 'root',
    'password': '',  # Coloque sua senha aqui se necessário
    'host': 'localhost',
    'database': 'cadastro_fornecedores'
}
```

## Passo 3: Instalar Dependências

```bash
pip install mysql-connector-python flask python-dotenv
```

## Passo 4: Iniciar o Servidor

```bash
python app.py
```

ou

```bash
flask run
```

## Campos do Formulário

O formulário de cadastro agora coleta apenas:
- **Nome da Empresa**
- **CNPJ** (14 dígitos)
- **E-mail**
- **Telefone**

## Endpoints Disponíveis

### POST /cadastro-fornecedor
Cadastra um novo fornecedor no sistema.

**Corpo da requisição (JSON):**
```json
{
    "nome": "Empresa LTDA",
    "cnpj": "12.345.678/0001-90",
    "email": "contato@empresa.com",
    "telefone": "(61) 99999-9999"
}
```

**Resposta de sucesso:**
```json
{
    "mensagem": "Fornecedor cadastrado com sucesso!",
    "id": 1
}
```

**Resposta de erro:**
```json
{
    "erro": "Descrição do erro"
}
```

### GET /fornecedores
Lista todos os fornecedores cadastrados.

**Resposta:**
```json
{
    "fornecedores": [
        {
            "id": 1,
            "nome": "Empresa LTDA",
            "cnpj": "12.345.678/0001-90",
            "email": "contato@empresa.com",
            "telefone": "(61) 99999-9999",
            "data_cadastro": "2025-11-09 10:30:00"
        }
    ]
}
```
