# 🛡️ Guia de Melhores Práticas de Segurança

## Proteções Implementadas no Sistema

### ✅ O que já está protegido:

1. **SQL Injection** - Totalmente protegido
2. **XSS (Cross-Site Scripting)** - Inputs sanitizados com html.escape
3. **DoS (Denial of Service)** - Limites de tamanho implementados
4. **Mass Assignment** - Validação explícita de campos

---

## 🔒 Recomendações Adicionais para Produção

### 1. Variáveis de Ambiente

**NUNCA deixe credenciais no código!**

Atual:
```python
db_config = {
    'user': 'root',
    'password': '',  # ⚠️ PERIGO!
    'host': 'localhost',
    'database': 'cadastro'
}
```

Recomendado - Criar arquivo `.env`:
```bash
DB_USER=seu_usuario
DB_PASSWORD=sua_senha_forte
DB_HOST=localhost
DB_DATABASE=cadastro
DB_PORT=3306
```

Código atualizado:
```python
from dotenv import load_dotenv
import os

load_dotenv()

db_config = {
    'user': os.getenv('DB_USER'),
    'password': os.getenv('DB_PASSWORD'),
    'host': os.getenv('DB_HOST'),
    'database': os.getenv('DB_DATABASE'),
    'port': os.getenv('DB_PORT', 3306)
}
```

### 2. HTTPS (SSL/TLS)

**Sempre use HTTPS em produção!**

```python
# Em produção
if __name__ == '__main__':
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=False,  # ⚠️ NUNCA True em produção!
        ssl_context='adhoc'  # Ou use certificado real
    )
```

### 3. CORS (Cross-Origin Resource Sharing)

Instalar:
```bash
pip install flask-cors
```

Configurar:
```python
from flask_cors import CORS

app = Flask(__name__)
CORS(app, resources={
    r"/*": {
        "origins": ["https://seudominio.com"],  # Especifique domínios permitidos
        "methods": ["GET", "POST"],
        "allow_headers": ["Content-Type"]
    }
})
```

### 4. Rate Limiting

Prevenir abuso de API:

```bash
pip install flask-limiter
```

```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

@app.route('/cadastro-fornecedor', methods=['POST'])
@limiter.limit("10 per minute")  # Máximo 10 cadastros por minuto
def cadastro_fornecedor():
    # ...
```

### 5. Logging Seguro

**NUNCA logue dados sensíveis!**

❌ Errado:
```python
print(f"Senha do usuário: {senha}")
print(f"CNPJ: {cnpj}")
```

✅ Correto:
```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

logger.info("Tentativa de cadastro de fornecedor")
logger.warning(f"Tentativa de SQL Injection detectada: {sanitize_for_log(termo)}")
```

### 6. Validação de E-mail Robusta

```bash
pip install email-validator
```

```python
from email_validator import validate_email, EmailNotValidError

def validar_email(email):
    try:
        valid = validate_email(email)
        return valid.email
    except EmailNotValidError:
        return None
```

### 7. Senhas de Banco Fortes

```bash
# Gerar senha forte no Linux/Mac
openssl rand -base64 32
```

Regras:
- Mínimo 16 caracteres
- Letras maiúsculas e minúsculas
- Números e símbolos
- Nunca use: admin, root123, password

### 8. Backup Regular

Configure backup automático:
```bash
# Crontab - Backup diário às 2h
0 2 * * * mysqldump -u root -p'senha' cadastro > /backup/cadastro_$(date +\%Y\%m\%d).sql
```

### 9. Auditoria

Adicione tabela de logs:
```sql
CREATE TABLE audit_log (
    id INT AUTO_INCREMENT PRIMARY KEY,
    usuario VARCHAR(255),
    acao VARCHAR(100),
    tabela VARCHAR(100),
    registro_id INT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ip_address VARCHAR(45)
);
```

### 10. Autenticação e Autorização

**Para sistemas em produção, adicione:**

```bash
pip install flask-jwt-extended
```

```python
from flask_jwt_extended import JWTManager, create_access_token, jwt_required

app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY')
jwt = JWTManager(app)

@app.route('/cadastro-fornecedor', methods=['POST'])
@jwt_required()  # Requer token JWT
def cadastro_fornecedor():
    # ...
```

---

## 📋 Checklist Pré-Produção

- [ ] Variáveis de ambiente configuradas (.env)
- [ ] Debug mode desabilitado (debug=False)
- [ ] HTTPS/SSL configurado
- [ ] CORS configurado corretamente
- [ ] Rate limiting implementado
- [ ] Logging configurado (sem dados sensíveis)
- [ ] Senha forte do banco de dados
- [ ] Backup automático configurado
- [ ] Auditoria de ações implementada
- [ ] Autenticação JWT implementada
- [ ] Firewall configurado
- [ ] Atualizações de segurança aplicadas
- [ ] Testes de penetração realizados
- [ ] Documentação de segurança atualizada

---

## 🚨 Avisos de Segurança

### NÃO FAZER EM PRODUÇÃO:

1. ❌ `debug=True`
2. ❌ `host='0.0.0.0'` sem firewall
3. ❌ Credenciais no código
4. ❌ Expor stack traces ao usuário
5. ❌ Permitir CORS de qualquer origem (`*`)
6. ❌ Usar senhas fracas
7. ❌ Logar dados sensíveis
8. ❌ Executar com usuário root
9. ❌ Ignorar atualizações de segurança
10. ❌ Não fazer backup

---

## 📚 Recursos Adicionais

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [Flask Security Best Practices](https://flask.palletsprojects.com/en/2.3.x/security/)
- [MySQL Security](https://dev.mysql.com/doc/refman/8.0/en/security.html)
- [Python Security](https://python.readthedocs.io/en/stable/library/security_warnings.html)

---

## ✅ Status Atual do Sistema

**Nível de Segurança:** 🟢 BOM (Desenvolvimento)

**Próximos Passos para Produção:**
1. Configurar variáveis de ambiente
2. Implementar HTTPS
3. Adicionar rate limiting
4. Configurar autenticação JWT
5. Implementar auditoria
6. Configurar backups
7. Realizar testes de penetração

---

**Última Atualização:** 9 de novembro de 2025
