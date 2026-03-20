import mysql.connector
import re

# Configuração do banco
db_config = {
    'user': 'root',
    'password': '',
    'host': 'localhost',
    'database': 'cadastro'
}

try:
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)
    
    # Lista todos os fornecedores
    cursor.execute("SELECT * FROM fornecedores")
    fornecedores = cursor.fetchall()
    
    print("=" * 80)
    print("FORNECEDORES CADASTRADOS NO BANCO:")
    print("=" * 80)
    
    for fornecedor in fornecedores:
        print(f"\nID: {fornecedor.get('id')}")
        print(f"Nome: {fornecedor.get('nome')}")
        print(f"CNPJ: {fornecedor.get('cnpj')}")
        
        # Mostra o CNPJ sem formatação
        cnpj_limpo = re.sub(r'\D', '', fornecedor.get('cnpj', ''))
        print(f"CNPJ (só números): {cnpj_limpo}")
        
        print(f"Email: {fornecedor.get('email')}")
        print(f"Telefone: {fornecedor.get('telefone')}")
        print("-" * 80)
    
    cursor.close()
    conn.close()
    
except Exception as e:
    print(f"Erro: {e}")
