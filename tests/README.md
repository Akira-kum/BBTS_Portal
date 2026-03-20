# 🧪 Testes Automatizados - BBTS

Esta pasta contém todos os testes automatizados do projeto.

## 📋 Testes Disponíveis

### 1. test_security.py
**Descrição:** Testes de segurança contra SQL Injection e outras vulnerabilidades.

**O que testa:**
- ✅ SQL Injection via DROP TABLE
- ✅ SQL Injection via UNION SELECT
- ✅ SQL Injection via OR 1=1
- ✅ SQL Injection via comentários SQL
- ✅ Injeção via CNPJ
- ✅ Injeção via Nome
- ✅ Injeção via E-mail
- ✅ SELECT aninhado
- ✅ Caractere nulo
- ✅ Busca legítima (deve funcionar)

**Como executar:**
```bash
# Certifique-se de que o servidor Flask está rodando
flask run

# Em outro terminal
python3 tests/test_security.py
```

**Resultado esperado:**
```
✅ TODOS OS TESTES PASSARAM!
Sistema está protegido contra SQL Injection
```

---

### 2. test_db.py
**Descrição:** Testes de conexão e estrutura do banco de dados.

**O que testa:**
- ✅ Conexão com MySQL
- ✅ Existência do banco de dados
- ✅ Estrutura da tabela fornecedores
- ✅ Dados cadastrados
- ✅ Formatação de CNPJ

**Como executar:**
```bash
python3 tests/test_db.py
```

**Pré-requisitos:**
- MySQL instalado e rodando
- Banco de dados `cadastro` criado
- Tabela `fornecedores` criada

---

## 🚀 Como Executar Todos os Testes

### Setup Inicial

1. **Instale as dependências:**
```bash
pip install -r requirements.txt
```

2. **Configure o banco de dados:**
```bash
mysql -u root -p < database/criar_tabela_fornecedores.sql
```

3. **Inicie o servidor Flask:**
```bash
flask run
```

### Executar Testes

**Terminal 1 - Servidor:**
```bash
flask run
```

**Terminal 2 - Testes:**
```bash
# Teste de segurança
python3 tests/test_security.py

# Teste de banco de dados
python3 tests/test_db.py
```

---

## 📊 Interpretando os Resultados

### ✅ Sucesso
```
✅ SUCESSO: Ataque foi bloqueado
```
Significa que a proteção está funcionando corretamente.

### ❌ Falha
```
❌ FALHA: Ataque não foi bloqueado!
```
Indica uma vulnerabilidade que precisa ser corrigida.

### ⚠️ Aviso
```
⚠️ AVISO: Resultado inesperado
```
Requer investigação adicional.

---

## 🔧 Adicionando Novos Testes

### Estrutura de um Teste

```python
def test_sua_funcionalidade():
    """
    Descrição do que está sendo testado
    """
    # Arrange (Preparar)
    dados = {"campo": "valor"}
    
    # Act (Executar)
    response = requests.post(url, json=dados)
    
    # Assert (Verificar)
    assert response.status_code == 200
    assert "chave" in response.json()
```

### Boas Práticas

1. **Nome descritivo:** `test_[funcionalidade]_[cenario]`
2. **Documentação:** Docstring explicando o teste
3. **Isolamento:** Cada teste deve ser independente
4. **Limpeza:** Remover dados de teste após execução
5. **Asserções claras:** Mensagens de erro descritivas

---

## 📝 Checklist de Testes

### Testes de Segurança
- [x] SQL Injection
- [x] XSS (Cross-Site Scripting)
- [ ] CSRF (Cross-Site Request Forgery)
- [ ] Autenticação
- [ ] Autorização
- [ ] Rate Limiting

### Testes de API
- [x] Cadastro de fornecedor
- [x] Busca de fornecedor
- [ ] Listagem de fornecedores
- [ ] Busca de licitações
- [ ] Análise com IA

### Testes de Banco de Dados
- [x] Conexão
- [x] Estrutura de tabelas
- [x] Validação de dados
- [ ] Integridade referencial
- [ ] Performance

### Testes de Frontend
- [ ] Formulários
- [ ] Validação de campos
- [ ] Exibição de resultados
- [ ] Tratamento de erros

---

## 🐛 Troubleshooting

### Erro: "Connection refused"
**Solução:** Certifique-se de que o Flask está rodando na porta 5000.

### Erro: "ModuleNotFoundError"
**Solução:** Instale as dependências: `pip install -r requirements.txt`

### Erro: "Access denied"
**Solução:** Verifique as credenciais do MySQL em `app.py`

### Teste falhou mas deveria passar
**Solução:** 
1. Verifique os logs do Flask
2. Execute o teste em modo debug
3. Revise o código da proteção

---

## 📈 Cobertura de Testes

**Atual:**
- Segurança: ~80%
- Banco de Dados: ~60%
- API: ~50%
- Frontend: ~10%

**Meta:**
- Segurança: 100%
- Banco de Dados: 90%
- API: 90%
- Frontend: 70%

---

## 🔄 CI/CD (Futuro)

Planejamento para integração contínua:

```yaml
# .github/workflows/tests.yml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Run tests
        run: |
          python3 tests/test_db.py
          python3 tests/test_security.py
```

---

## 📚 Referências

- [pytest Documentation](https://docs.pytest.org/)
- [Python unittest](https://docs.python.org/3/library/unittest.html)
- [OWASP Testing Guide](https://owasp.org/www-project-web-security-testing-guide/)
- [Flask Testing](https://flask.palletsprojects.com/en/2.3.x/testing/)

---

**Última Atualização:** 09/11/2025  
**Próxima Revisão:** Adicionar testes de frontend e CI/CD
