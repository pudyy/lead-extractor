import re
from typing import List, Set

def extract_emails(text: str) -> List[str]:
    """
    Extrair emails de texto usando regex avançado
    
    Args:
        text (str): Texto para extrair emails
        
    Returns:
        List[str]: Lista de emails únicos encontrados
    """
    if not text:
        return []
    
    # Regex robusto para emails
    email_pattern = r'''
        \b                          # Palavra completa
        [A-Za-z0-9]                 # Primeiro char deve ser alfanumérico
        [A-Za-z0-9._%+-]*           # Chars permitidos no nome
        @                           # @ obrigatório
        [A-Za-z0-9]                 # Primeiro char do domínio
        [A-Za-z0-9.-]*              # Chars do domínio
        \.                          # Ponto obrigatório
        [A-Za-z]{2,}                # TLD com pelo menos 2 chars
        \b                          # Fim da palavra
    '''
    
    # Encontrar todos os emails
    emails = re.findall(email_pattern, text, re.VERBOSE | re.IGNORECASE)
    
    # Limpar e validar
    clean_emails = []
    for email in emails:
        email = email.lower().strip()
        
        # Validações básicas
        if is_valid_email(email):
            clean_emails.append(email)
    
    # Remover duplicatas mantendo ordem
    return list(dict.fromkeys(clean_emails))

def is_valid_email(email: str) -> bool:
    """
    Validar se email está em formato correto
    
    Args:
        email (str): Email para validar
        
    Returns:
        bool: True se válido
    """
    # Verificações básicas
    if not email or email.count('@') != 1:
        return False
    
    name, domain = email.split('@')
    
    # Nome não pode estar vazio
    if not name or len(name) < 1:
        return False
    
    # Domínio deve ter pelo menos um ponto
    if '.' not in domain or domain.startswith('.') or domain.endswith('.'):
        return False
    
    # TLD deve ter pelo menos 2 chars
    tld = domain.split('.')[-1]
    if len(tld) < 2:
        return False
    
    # Não pode ter caracteres especiais inválidos
    invalid_chars = ['<', '>', '(', ')', '[', ']', '\\', ',', ';', ':', '"']
    if any(char in email for char in invalid_chars):
        return False
    
    return True

def extract_emails_with_context(text: str, context_chars: int = 50) -> List[dict]:
    """
    Extrair emails com contexto do texto ao redor
    
    Args:
        text (str): Texto para extrair
        context_chars (int): Quantidade de chars de contexto
        
    Returns:
        List[dict]: Lista com email e contexto
    """
    emails_with_context = []
    emails = extract_emails(text)
    
    for email in emails:
        # Encontrar posição no texto
        start_pos = text.lower().find(email.lower())
        if start_pos != -1:
            # Extrair contexto
            context_start = max(0, start_pos - context_chars)
            context_end = min(len(text), start_pos + len(email) + context_chars)
            context = text[context_start:context_end].strip()
            
            emails_with_context.append({
                'email': email,
                'context': context,
                'position': start_pos
            })
    
    return emails_with_context

# Função auxiliar para testar
if __name__ == '__main__':
    test_text = """
    Entre em contato conosco através dos seguintes emails:
    vendas@empresa.com.br
    suporte@techsolution.com
    contato@inovacao-systems.net
    Email inválido: test@.com
    Outro válido: joao.silva@consultoria.org
    """
    
    emails = extract_emails(test_text)
    print("📧 Emails encontrados:")
    for email in emails:
        print(f"  - {email}")