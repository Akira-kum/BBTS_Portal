# 📚 Documentação do Projeto BBTS

Esta pasta contém toda a documentação técnica e de usuário do projeto.

## 📄 Documentos Disponíveis

### 1. INSTRUCOES_FORNECEDORES.md
**Descrição:** Guia completo para usar o módulo de cadastro e busca de fornecedores.

**Conteúdo:**
- Como configurar o banco de dados
- Como cadastrar fornecedores
- Como buscar fornecedores
- Exemplos de requisições API
- Troubleshooting

**Público-alvo:** Desenvolvedores e usuários técnicos

---

### 2. MELHORES_PRATICAS.md
**Descrição:** Guia de boas práticas de segurança e desenvolvimento para produção.

**Conteúdo:**
- Configuração de variáveis de ambiente
- Implementação de HTTPS/SSL
- Rate limiting
- Autenticação JWT
- Logging seguro
- Backup e auditoria
- Checklist pré-produção

**Público-alvo:** DevOps, administradores de sistema, desenvolvedores

---

### 3. SEGURANCA_SQL.md
**Descrição:** Documentação completa das proteções contra SQL Injection implementadas.

**Conteúdo:**
- Prepared Statements
- Sanitização de inputs
- Validação de dados
- Escape de caracteres especiais
- Blacklist de comandos SQL
- Exemplos de testes
- Checklist de segurança

**Público-alvo:** Desenvolvedores, auditores de segurança

---

## 🔍 Como Usar Esta Documentação

### Para Desenvolvedores
1. Leia **SEGURANCA_SQL.md** para entender as proteções implementadas
2. Consulte **MELHORES_PRATICAS.md** antes de fazer deploy
3. Use **INSTRUCOES_FORNECEDORES.md** para integrar o módulo de fornecedores

### Para Administradores
1. Siga **INSTRUCOES_FORNECEDORES.md** para configurar o banco
2. Implemente as práticas de **MELHORES_PRATICAS.md** em produção
3. Revise **SEGURANCA_SQL.md** para auditorias de segurança

### Para Auditores de Segurança
1. Analise **SEGURANCA_SQL.md** para verificar as proteções
2. Execute os testes em `/tests/test_security.py`
3. Valide as configurações de **MELHORES_PRATICAS.md**

---

## 📋 Índice Rápido

### Segurança
- [Proteção SQL Injection](./SEGURANCA_SQL.md)
- [Configuração HTTPS](./MELHORES_PRATICAS.md#https-ssltls)
- [Autenticação JWT](./MELHORES_PRATICAS.md#autenticação-e-autorização)
- [Rate Limiting](./MELHORES_PRATICAS.md#rate-limiting)

### Banco de Dados
- [Criar Tabelas](./INSTRUCOES_FORNECEDORES.md#passo-1-criar-o-banco-de-dados)
- [Configuração](./INSTRUCOES_FORNECEDORES.md#passo-2-verificar-configuração-do-banco)
- [Backup](./MELHORES_PRATICAS.md#backup-regular)

### API
- [Endpoints](./INSTRUCOES_FORNECEDORES.md#endpoints-disponíveis)
- [Exemplos de Requisições](./INSTRUCOES_FORNECEDORES.md#post-cadastro-fornecedor)
- [Códigos de Erro](./INSTRUCOES_FORNECEDORES.md#resposta-de-erro)

---

## 🆕 Atualizações Recentes

**09/11/2025:**
- ✅ Adicionada documentação completa de segurança
- ✅ Criado guia de melhores práticas
- ✅ Documentadas todas as proteções SQL Injection
- ✅ Adicionados exemplos de uso da API

---

## 📞 Suporte

Se você não encontrou a informação que procura:

1. Verifique o [README principal](../README.md)
2. Consulte a [estrutura do projeto](../STRUCTURE.md)
3. Execute os testes em `/tests`
4. Abra uma issue no GitHub

---

**Mantenha esta documentação atualizada sempre que fizer mudanças no projeto!**
