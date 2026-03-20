# 🗄️ Scripts de Banco de Dados - BBTS

Esta pasta contém todos os scripts SQL para criação, manutenção e migração do banco de dados.

## 📋 Scripts Disponíveis

### 1. criar_tabela_fornecedores.sql
**Descrição:** Script para criar o banco de dados e a tabela de fornecedores.

**O que faz:**
- Cria o banco de dados `cadastro` (se não existir)
- Cria a tabela `fornecedores` com:
  - `id` (INT, auto increment, PK)
  - `nome` (VARCHAR 255, NOT NULL)
  - `cnpj` (VARCHAR 18, NOT NULL, UNIQUE)
  - `email` (VARCHAR 255, NOT NULL)
  - `telefone` (VARCHAR 20, NOT NULL)
  - `data_cadastro` (TIMESTAMP, default CURRENT_TIMESTAMP)
- Cria índices para otimização:
  - Índice único em `cnpj`
  - Índice em `nome`

**Como executar:**
```bash
# Via terminal
mysql -u root -p < database/criar_tabela_fornecedores.sql

# Ou manualmente no MySQL
mysql -u root -p
source database/criar_tabela_fornecedores.sql
```

---

## 🏗️ Estrutura do Banco de Dados

### Banco: `cadastro`

#### Tabela: `fornecedores`

| Coluna | Tipo | Restrições | Descrição |
|--------|------|------------|-----------|
| `id` | INT | PRIMARY KEY, AUTO_INCREMENT | Identificador único |
| `nome` | VARCHAR(255) | NOT NULL, INDEX | Nome da empresa |
| `cnpj` | VARCHAR(18) | NOT NULL, UNIQUE, INDEX | CNPJ formatado |
| `email` | VARCHAR(255) | NOT NULL | E-mail de contato |
| `telefone` | VARCHAR(20) | NOT NULL | Telefone de contato |
| `data_cadastro` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Data de criação |

**Índices:**
- `PRIMARY KEY (id)` - Chave primária
- `UNIQUE KEY unique_cnpj (cnpj)` - Garante CNPJs únicos
- `INDEX idx_nome (nome)` - Otimiza buscas por nome
- `INDEX idx_cnpj (cnpj)` - Otimiza buscas por CNPJ

---

## 🚀 Setup Inicial

### 1. Verificar MySQL

```bash
# Verificar se o MySQL está rodando
mysql --version

# Iniciar o MySQL (se necessário)
# macOS
brew services start mysql

# Linux
sudo systemctl start mysql

# Windows
net start mysql
```

### 2. Criar o Banco

```bash
mysql -u root -p < database/criar_tabela_fornecedores.sql
```

### 3. Verificar Criação

```sql
-- Entrar no MySQL
mysql -u root -p

-- Verificar bancos
SHOW DATABASES;

-- Usar o banco
USE cadastro;

-- Verificar tabelas
SHOW TABLES;

-- Ver estrutura da tabela
DESCRIBE fornecedores;
```

---

## 🔧 Manutenção do Banco

### Backup

#### Backup Completo
```bash
# Backup do banco inteiro
mysqldump -u root -p cadastro > backup_cadastro_$(date +%Y%m%d).sql

# Backup apenas da estrutura
mysqldump -u root -p --no-data cadastro > backup_structure.sql

# Backup apenas dos dados
mysqldump -u root -p --no-create-info cadastro > backup_data.sql
```

#### Restaurar Backup
```bash
mysql -u root -p cadastro < backup_cadastro_20251109.sql
```

### Limpeza

#### Remover dados de teste
```sql
-- Remover fornecedor específico
DELETE FROM fornecedores WHERE id = 1;

-- Limpar todos os dados (cuidado!)
TRUNCATE TABLE fornecedores;

-- Resetar auto_increment
ALTER TABLE fornecedores AUTO_INCREMENT = 1;
```

### Otimização

#### Análise de performance
```sql
-- Ver uso de índices
SHOW INDEX FROM fornecedores;

-- Analisar queries lentas
EXPLAIN SELECT * FROM fornecedores WHERE nome LIKE '%empresa%';

-- Otimizar tabela
OPTIMIZE TABLE fornecedores;

-- Analisar tabela
ANALYZE TABLE fornecedores;
```

---

## 📊 Queries Úteis

### Consultas Básicas

```sql
-- Listar todos os fornecedores
SELECT * FROM fornecedores ORDER BY nome;

-- Contar fornecedores
SELECT COUNT(*) as total FROM fornecedores;

-- Buscar por CNPJ
SELECT * FROM fornecedores WHERE cnpj = '12.345.678/0001-90';

-- Buscar por nome (parcial)
SELECT * FROM fornecedores WHERE nome LIKE '%empresa%';

-- Fornecedores cadastrados hoje
SELECT * FROM fornecedores WHERE DATE(data_cadastro) = CURDATE();

-- Últimos 10 cadastros
SELECT * FROM fornecedores ORDER BY data_cadastro DESC LIMIT 10;
```

### Relatórios

```sql
-- Total de fornecedores por mês
SELECT 
    DATE_FORMAT(data_cadastro, '%Y-%m') as mes,
    COUNT(*) as total
FROM fornecedores
GROUP BY mes
ORDER BY mes DESC;

-- CNPJs duplicados (não deveria existir)
SELECT cnpj, COUNT(*) as qtd
FROM fornecedores
GROUP BY cnpj
HAVING qtd > 1;
```

---

## 🔒 Segurança

### Criar Usuário para a Aplicação

```sql
-- Criar usuário específico para o app
CREATE USER 'bbts_app'@'localhost' IDENTIFIED BY 'senha_forte_aqui';

-- Conceder permissões apenas necessárias
GRANT SELECT, INSERT, UPDATE ON cadastro.fornecedores TO 'bbts_app'@'localhost';

-- Aplicar mudanças
FLUSH PRIVILEGES;
```

### Configurar no app.py

```python
db_config = {
    'user': 'bbts_app',
    'password': 'senha_forte_aqui',
    'host': 'localhost',
    'database': 'cadastro'
}
```

### Revogar Permissões

```sql
-- Remover permissões
REVOKE ALL PRIVILEGES ON cadastro.* FROM 'bbts_app'@'localhost';

-- Deletar usuário
DROP USER 'bbts_app'@'localhost';
```

---

## 🔄 Migrações (Futuro)

### Adicionar Nova Coluna

```sql
-- Adicionar coluna de endereço
ALTER TABLE fornecedores 
ADD COLUMN endereco VARCHAR(255) AFTER telefone;

-- Adicionar coluna com valor padrão
ALTER TABLE fornecedores 
ADD COLUMN ativo BOOLEAN DEFAULT TRUE;
```

### Criar Tabela de Auditoria

```sql
CREATE TABLE IF NOT EXISTS audit_fornecedores (
    id INT AUTO_INCREMENT PRIMARY KEY,
    fornecedor_id INT NOT NULL,
    acao VARCHAR(50) NOT NULL,
    usuario VARCHAR(100),
    dados_antigos JSON,
    dados_novos JSON,
    data_hora TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_fornecedor (fornecedor_id),
    INDEX idx_data (data_hora)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

---

## 🐛 Troubleshooting

### Erro: "Access denied"
**Solução:**
```bash
# Resetar senha do root
mysql -u root

# Ou usar sudo
sudo mysql
```

### Erro: "Database doesn't exist"
**Solução:**
```sql
CREATE DATABASE cadastro;
```

### Erro: "Table already exists"
**Solução:** Tabela já foi criada. Use `DROP TABLE` se quiser recriar.

### Erro: "Cannot connect to MySQL server"
**Solução:**
```bash
# Verificar se está rodando
ps aux | grep mysql

# Iniciar o serviço
brew services start mysql  # macOS
sudo systemctl start mysql  # Linux
```

---

## 📈 Monitoramento

### Tamanho do Banco

```sql
-- Tamanho da tabela
SELECT 
    table_name AS 'Tabela',
    ROUND(((data_length + index_length) / 1024 / 1024), 2) AS 'Tamanho (MB)'
FROM information_schema.TABLES 
WHERE table_schema = 'cadastro'
ORDER BY (data_length + index_length) DESC;
```

### Performance

```sql
-- Queries lentas
SHOW FULL PROCESSLIST;

-- Status do servidor
SHOW STATUS LIKE '%thread%';
SHOW STATUS LIKE '%connect%';
```

---

## 📚 Referências

- [MySQL Documentation](https://dev.mysql.com/doc/)
- [MySQL Performance Tuning](https://dev.mysql.com/doc/refman/8.0/en/optimization.html)
- [MySQL Security](https://dev.mysql.com/doc/refman/8.0/en/security.html)

---

**Última Atualização:** 09/11/2025  
**Próxima Revisão:** Adicionar scripts de migração e auditoria
