import re
from typing import List

def extract_phones(text: str) -> List[str]:
    """
    Extrair telefones brasileiros de texto
    
    Args:
        text (str): Texto para extrair telefones
        
    Returns:
        List[str]: Lista de telefones formatados
    """
    if not text:
        return []
    
    # Padrões para telefones brasileiros
    patterns = [
        # (11) 99999-9999 ou (11) 9999-9999
        r'\(\d{2}\)\s*\d{4,5}[-\s]?\d{4}',
        
        # 11 99999-9999 ou 11 9999-9999
        r'\b\d{2}\s+\d{4,5}[-\s]?\d{4}\b',
        
        # +55 (11) 99999-9999
        r'\+55\s*\(\d{2}\)\s*\d{4,5}[-\s]?\d{4}',
        
        # +55 11 99999-9999
        r'\+55\s+\d{2}\s+\d{4,5}[-\s]?\d{4}',
        
        # 11999999999 (sem formatação)
        r'\b\d{10,11}\b',
        
        # WhatsApp: 11 9 9999-9999
        r'\b\d{2}\s+9\s+\d{4}[-\s]?\d{4}\b'
    ]
    
    found_phones = []
    
    for pattern in patterns:
        matches = re.findall(pattern, text)
        found_phones.extend(matches)
    
    # Limpar e formatar
    clean_phones = []
    for phone in found_phones:
        formatted_phone = format_phone(phone)
        if formatted_phone and is_valid_phone(formatted_phone):
            clean_phones.append(formatted_phone)
    
    # Remover duplicatas
    return list(dict.fromkeys(clean_phones))

def format_phone(phone: str) -> str:
    """
    Formatar telefone para padrão brasileiro
    
    Args:
        phone (str): Telefone bruto
        
    Returns:
        str: Telefone formatado
    """
    # Remover tudo exceto números
    digits = re.sub(r'\D', '', phone)
    
    # Remover +55 se presente
    if digits.startswith('55') and len(digits) >= 12:
        digits = digits[2:]
    
    # Formatação baseada no tamanho
    if len(digits) == 10:  # Fixo: 1133334444
        return f"({digits[:2]}) {digits[2:6]}-{digits[6:]}"
    elif len(digits) == 11:  # Celular: 11999994444
        return f"({digits[:2]}) {digits[2:7]}-{digits[7:]}"
    
    return phone.strip()  # Retorna original se não conseguir formatar

def is_valid_phone(phone: str) -> bool:
    """
    Validar se telefone está em formato válido
    
    Args:
        phone (str): Telefone para validar
        
    Returns:
        bool: True se válido
    """
    if not phone:
        return False
    
    # Extrair apenas números
    digits = re.sub(r'\D', '', phone)
    
    # Deve ter 10 ou 11 dígitos
    if len(digits) not in [10, 11]:
        return False
    
    # Código de área válido (11-99)
    area_code = digits[:2]
    if not (11 <= int(area_code) <= 99):
        return False
    
    # Para celular (11 dígitos), deve começar com 9
    if len(digits) == 11 and digits[2] != '9':
        return False
    
    # Não pode ser sequência repetida
    if len(set(digits)) <= 2:  # Ex: 1111111111
        return False
    
    return True

def extract_phones_with_type(text: str) -> List[dict]:
    """
    Extrair telefones identificando o tipo
    
    Args:
        text (str): Texto para extrair
        
    Returns:
        List[dict]: Lista com telefone e tipo
    """
    phones_with_type = []
    phones = extract_phones(text)
    
    # Palavras-chave para identificar tipos
    keywords = {
        'whatsapp': ['whatsapp', 'whats', 'wpp', 'zap'],
        'celular': ['celular', 'cel', 'móvel', 'mobile'],
        'comercial': ['comercial', 'trabalho', 'empresa', 'vendas'],
        'residencial': ['residencial', 'casa', 'fixo'],
        'suporte': ['suporte', 'atendimento', 'sac']
    }
    
    for phone in phones:
        # Encontrar contexto do telefone
        phone_pos = text.lower().find(phone.lower())
        if phone_pos == -1:
            # Tentar sem formatação
            digits = re.sub(r'\D', '', phone)
            phone_pos = text.find(digits)
        
        phone_type = 'geral'
        
        if phone_pos != -1:
            # Pegar contexto de 100 chars antes e depois
            context_start = max(0, phone_pos - 100)
            context_end = min(len(text), phone_pos + len(phone) + 100)
            context = text[context_start:context_end].lower()
            
            # Identificar tipo baseado no contexto
            for tipo, words in keywords.items():
                if any(word in context for word in words):
                    phone_type = tipo
                    break
        
        phones_with_type.append({
            'phone': phone,
            'type': phone_type,
            'formatted': format_phone(phone)
        })
    
    return phones_with_type

# Função para teste
if __name__ == '__main__':
    test_text = """
    Nossa empresa está localizada em São Paulo.
    Telefone comercial: (11) 3333-4444
    WhatsApp: (11) 99999-8888
    Celular do gerente: 11 97777-6666
    Fixo da recepção: (11) 2222-1111
    Suporte técnico: +55 11 95555-4444
    """
    
    phones = extract_phones(test_text)
    print("📱 Telefones encontrados:")
    for phone in phones:
        print(f"  - {phone}")