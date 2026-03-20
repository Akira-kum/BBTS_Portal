#!/usr/bin/env python3
"""
Script de teste de segurança - SQL Injection
Testa se o sistema está protegido contra ataques comuns
"""

import requests
import json

# URL base da API
BASE_URL = "http://localhost:5000"

# Cores para output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
RESET = '\033[0m'

def test_sql_injection(test_name, endpoint, payload, should_block=True):
    """
    Testa uma tentativa de SQL Injection
    """
    print(f"\n{YELLOW}Testando:{RESET} {test_name}")
    print(f"Payload: {payload}")
    
    try:
        response = requests.post(
            f"{BASE_URL}{endpoint}",
            json=payload,
            headers={'Content-Type': 'application/json'},
            timeout=5
        )
        
        data = response.json()
        
        # Se deve bloquear e não retornou erro, falhou
        if should_block and response.status_code == 200 and data.get('fornecedores'):
            print(f"{RED}❌ FALHA: Ataque não foi bloqueado!{RESET}")
            print(f"Resposta: {data}")
            return False
        
        # Se deve bloquear e retornou erro, passou
        if should_block and (response.status_code >= 400 or data.get('erro')):
            print(f"{GREEN}✅ SUCESSO: Ataque foi bloqueado{RESET}")
            print(f"Mensagem: {data.get('erro', data.get('mensagem'))}")
            return True
        
        # Se não deve bloquear e funcionou normalmente, passou
        if not should_block and response.status_code == 200:
            print(f"{GREEN}✅ SUCESSO: Busca legítima funcionou{RESET}")
            return True
            
        print(f"{YELLOW}⚠ AVISO: Resultado inesperado{RESET}")
        return False
        
    except Exception as e:
        print(f"{RED}❌ ERRO: {e}{RESET}")
        return False

def main():
    print("=" * 80)
    print("TESTE DE SEGURANÇA - SQL INJECTION")
    print("=" * 80)
    
    tests_passed = 0
    tests_total = 0
    
    # TESTE 1: DROP TABLE
    tests_total += 1
    if test_sql_injection(
        "Tentativa de DROP TABLE",
        "/buscar-fornecedor",
        {"termo_busca": "'; DROP TABLE fornecedores; --"},
        should_block=True
    ):
        tests_passed += 1
    
    # TESTE 2: UNION SELECT
    tests_total += 1
    if test_sql_injection(
        "Tentativa de UNION SELECT",
        "/buscar-fornecedor",
        {"termo_busca": "' UNION SELECT password FROM users --"},
        should_block=True
    ):
        tests_passed += 1
    
    # TESTE 3: OR 1=1
    tests_total += 1
    if test_sql_injection(
        "Tentativa de bypass com OR 1=1",
        "/buscar-fornecedor",
        {"termo_busca": "' OR '1'='1"},
        should_block=True
    ):
        tests_passed += 1
    
    # TESTE 4: Comentário SQL
    tests_total += 1
    if test_sql_injection(
        "Tentativa com comentário SQL",
        "/buscar-fornecedor",
        {"termo_busca": "admin' --"},
        should_block=True
    ):
        tests_passed += 1
    
    # TESTE 5: CNPJ com SQL Injection
    tests_total += 1
    if test_sql_injection(
        "Tentativa via CNPJ",
        "/cadastro-fornecedor",
        {
            "nome": "Empresa Teste",
            "cnpj": "12345678000190'; DROP TABLE fornecedores; --",
            "email": "teste@teste.com",
            "telefone": "(11) 99999-9999"
        },
        should_block=True
    ):
        tests_passed += 1
    
    # TESTE 6: Nome com SQL Injection
    tests_total += 1
    if test_sql_injection(
        "Tentativa via Nome",
        "/cadastro-fornecedor",
        {
            "nome": "Empresa'; DELETE FROM fornecedores; --",
            "cnpj": "12345678000190",
            "email": "teste@teste.com",
            "telefone": "(11) 99999-9999"
        },
        should_block=True
    ):
        tests_passed += 1
    
    # TESTE 7: Email com SQL Injection
    tests_total += 1
    if test_sql_injection(
        "Tentativa via Email",
        "/cadastro-fornecedor",
        {
            "nome": "Empresa Teste",
            "cnpj": "12345678000190",
            "email": "admin'@teste.com'; DROP TABLE --",
            "telefone": "(11) 99999-9999"
        },
        should_block=True
    ):
        tests_passed += 1
    
    # TESTE 8: SELECT aninhado
    tests_total += 1
    if test_sql_injection(
        "Tentativa com SELECT aninhado",
        "/buscar-fornecedor",
        {"termo_busca": "'; SELECT * FROM fornecedores WHERE '1'='1"},
        should_block=True
    ):
        tests_passed += 1
    
    # TESTE 9: Caractere nulo
    tests_total += 1
    if test_sql_injection(
        "Tentativa com caractere nulo",
        "/buscar-fornecedor",
        {"termo_busca": "teste\x00'; DROP TABLE fornecedores; --"},
        should_block=True
    ):
        tests_passed += 1
    
    # TESTE 10: Busca legítima deve funcionar
    tests_total += 1
    if test_sql_injection(
        "Busca legítima por nome",
        "/buscar-fornecedor",
        {"termo_busca": "Empresa"},
        should_block=False
    ):
        tests_passed += 1
    
    # Resultados finais
    print("\n" + "=" * 80)
    print("RESULTADOS FINAIS")
    print("=" * 80)
    print(f"Testes executados: {tests_total}")
    print(f"Testes aprovados: {GREEN}{tests_passed}{RESET}")
    print(f"Testes falhados: {RED}{tests_total - tests_passed}{RESET}")
    
    if tests_passed == tests_total:
        print(f"\n{GREEN}✅ TODOS OS TESTES PASSARAM!{RESET}")
        print(f"{GREEN}Sistema está protegido contra SQL Injection{RESET}")
    else:
        print(f"\n{RED}❌ ALGUNS TESTES FALHARAM!{RESET}")
        print(f"{RED}Revisar proteções de segurança{RESET}")
    
    print("=" * 80)

if __name__ == "__main__":
    print("\n⚠️  ATENÇÃO: Certifique-se de que o servidor Flask está rodando!")
    print("Execute: flask run\n")
    
    input("Pressione ENTER para iniciar os testes...")
    main()
