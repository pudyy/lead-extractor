import requests
import re
import time
import json
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
from typing import List, Dict, Optional
import logging
from urllib.parse import urlencode, quote

logger = logging.getLogger(__name__)

class CasaDosDadosAdvancedScraper:
    def __init__(self):
        self.base_url = "https://casadosdados.com.br"
        self.search_url = f"{self.base_url}/solucao/cnpj/pesquisa-avancada"
        self.api_url = f"{self.base_url}/api/cnpj/pesquisa"  # URL possível da API
        self.ua = UserAgent()
        self.session = requests.Session()
        
        # Headers mais robustos
        self.session.headers.update({
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Cache-Control': 'max-age=0',
        })
    
    def advanced_search(self, 
                       query: str = "", 
                       estado: str = "", 
                       cidade: str = "", 
                       cnae: str = "", 
                       situacao: str = "ATIVA",
                       porte: str = "",
                       max_results: int = 20) -> List[Dict]:
        """
        Busca avançada no Casa dos Dados com filtros
        
        Args:
            query: Razão social, CNPJ ou nome fantasia
            estado: Sigla do estado (SP, RJ, MG, etc)
            cidade: Nome da cidade
            cnae: Código ou descrição do CNAE
            situacao: ATIVA, BAIXADA, SUSPENSA, etc
            porte: MEI, ME, EPP, GRANDE
            max_results: Máximo de resultados
            
        Returns:
            Lista de empresas encontradas
        """
        try:
            logger.info(f"🔍 Busca avançada: {query} | Estado: {estado} | Cidade: {cidade}")
            
            # Primeiro, vamos pegar a página de pesquisa avançada para entender a estrutura
            initial_response = self.session.get(self.search_url, timeout=15)
            initial_response.raise_for_status()
            
            soup = BeautifulSoup(initial_response.content, 'html.parser')
            
            # Tentar encontrar tokens CSRF ou outros campos necessários
            csrf_token = None
            csrf_input = soup.find('input', {'name': '_token'}) or soup.find('meta', {'name': 'csrf-token'})
            if csrf_input:
                csrf_token = csrf_input.get('value') or csrf_input.get('content')
            
            # Preparar dados do formulário de pesquisa avançada
            search_data = {
                'razao_social': query,
                'nome_fantasia': query if not query.replace('.', '').replace('-', '').replace('/', '').isdigit() else '',
                'cnpj': query if query.replace('.', '').replace('-', '').replace('/', '').isdigit() else '',
                'estado': estado.upper() if estado else '',
                'municipio': cidade.title() if cidade else '',
                'cnae': cnae,
                'situacao_cadastral': situacao.upper(),
                'porte_empresa': porte.upper(),
                'limite': min(max_results, 100)  # Limitar para não sobrecarregar
            }
            
            if csrf_token:
                search_data['_token'] = csrf_token
            
            # Tentar diferentes métodos de busca
            companies = []
            
            # Método 1: POST para pesquisa avançada
            companies = self._try_advanced_post_search(search_data)
            
            # Método 2: GET com parâmetros na URL (fallback)
            if not companies:
                companies = self._try_url_search(search_data)
            
            # Método 3: Scraping direto da página (último recurso)
            if not companies:
                companies = self._try_page_scraping(query, max_results)
            
            logger.info(f"✅ Encontradas {len(companies)} empresas")
            return companies[:max_results]
            
        except Exception as e:
            logger.error(f"❌ Erro na busca avançada: {e}")
            return []
    
    def _try_advanced_post_search(self, search_data: Dict) -> List[Dict]:
        """Tentar busca via POST"""
        try:
            # Headers específicos para POST
            post_headers = {
                'Content-Type': 'application/x-www-form-urlencoded',
                'Referer': self.search_url,
                'X-Requested-With': 'XMLHttpRequest'
            }
            
            response = self.session.post(
                self.search_url, 
                data=search_data, 
                headers=post_headers,
                timeout=15
            )
            
            if response.status_code == 200:
                return self._parse_search_response(response)
                
        except Exception as e:
            logger.warning(f"⚠️ POST search falhou: {e}")
        
        return []
    
    def _try_url_search(self, search_data: Dict) -> List[Dict]:
        """Tentar busca via GET com parâmetros na URL"""
        try:
            # Construir URL com parâmetros
            params = {k: v for k, v in search_data.items() if v and k != '_token'}
            search_url_with_params = f"{self.search_url}?{urlencode(params)}"
            
            response = self.session.get(search_url_with_params, timeout=15)
            
            if response.status_code == 200:
                return self._parse_search_response(response)
                
        except Exception as e:
            logger.warning(f"⚠️ URL search falhou: {e}")
        
        return []
    
    def _try_page_scraping(self, query: str, max_results: int) -> List[Dict]:
        """Scraping direto da página como último recurso"""
        try:
            # Usar a busca simples como fallback
            simple_search_url = f"{self.base_url}/solucao/cnpj"
            
            response = self.session.get(
                simple_search_url,
                params={'q': query, 'page': 1},
                timeout=15
            )
            
            if response.status_code == 200:
                return self._parse_search_response(response)
                
        except Exception as e:
            logger.warning(f"⚠️ Page scraping falhou: {e}")
        
        return []
    
    def _parse_search_response(self, response) -> List[Dict]:
        """Parsear resposta da busca"""
        try:
            soup = BeautifulSoup(response.content, 'html.parser')
            companies = []
            
            # Procurar por cards/divs de empresa
            company_elements = (
                soup.find_all('div', class_=re.compile(r'empresa|company|result|card', re.I)) +
                soup.find_all('tr', class_=re.compile(r'empresa|company|result', re.I)) +
                soup.find_all('a', href=re.compile(r'/cnpj/.*\d{14}')) +
                soup.find_all('a', href=re.compile(r'/solucao/cnpj/.*-\d+'))
            )
            
            for element in company_elements:
                try:
                    company_data = self._extract_company_from_element(element)
                    if company_data:
                        companies.append(company_data)
                except Exception as e:
                    continue
            
            # Se não encontrou elementos específicos, tentar extrair todos os links de CNPJ
            if not companies:
                cnpj_links = soup.find_all('a', href=re.compile(r'cnpj.*\d{14}|\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}'))
                
                for link in cnpj_links[:10]:  # Limitar para não sobrecarregar
                    try:
                        href = link.get('href')
                        if href:
                            full_url = href if href.startswith('http') else self.base_url + href
                            company_data = self._extract_detailed_company_data(full_url)
                            if company_data:
                                companies.append(company_data)
                            time.sleep(1)  # Delay entre requests
                    except Exception as e:
                        continue
            
            return companies
            
        except Exception as e:
            logger.error(f"❌ Erro ao parsear resposta: {e}")
            return []
    
    def _extract_company_from_element(self, element) -> Optional[Dict]:
        """Extrair dados básicos da empresa de um elemento"""
        try:
            company_data = {
                'source': 'casa_dos_dados_advanced',
                'name': '',
                'company': '',
                'cnpj': '',
                'email': '',
                'phone': '',
                'address': '',
                'city': '',
                'state': '',
                'website': '',
                'status': '',
                'confidence': 90.0
            }
            
            # Extrair texto do elemento
            element_text = element.get_text(separator=' ', strip=True)
            
            # Extrair CNPJ
            cnpj_match = re.search(r'(\d{14}|\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2})', element_text)
            if cnpj_match:
                company_data['cnpj'] = cnpj_match.group(1)
            
            # Extrair nome da empresa
            # Procurar por texto em negrito, títulos, etc.
            name_element = (
                element.find('strong') or 
                element.find('b') or 
                element.find('h1') or 
                element.find('h2') or 
                element.find('h3') or
                element.find(class_=re.compile(r'name|title|empresa|razao', re.I))
            )
            
            if name_element:
                company_data['company'] = name_element.get_text(strip=True)
                company_data['name'] = company_data['company']
            
            # Se tiver link, extrair dados detalhados
            link = element.find('a', href=True) or (element if element.name == 'a' else None)
            if link:
                href = link.get('href')
                if href and ('cnpj' in href or re.search(r'\d{14}', href)):
                    full_url = href if href.startswith('http') else self.base_url + href
                    detailed_data = self._extract_detailed_company_data(full_url)
                    if detailed_data:
                        company_data.update(detailed_data)
            
            # Validar se tem dados suficientes
            if company_data['company'] or company_data['cnpj']:
                return company_data
            
            return None
            
        except Exception as e:
            return None
    
    def _extract_detailed_company_data(self, url: str) -> Optional[Dict]:
        """Extrair dados detalhados da página da empresa"""
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            page_text = response.text
            
            company_data = {
                'source': 'casa_dos_dados_advanced',
                'url': url
            }
            
            # Extrair dados usando padrões regex no texto completo
            patterns = {
                'cnpj': r'CNPJ[:\s]*(\d{14}|\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2})',
                'company': r'Razão Social[:\s]*([^\n\r]+)',
                'email': r'[Ee]-?mail[:\s]*([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})',
                'phone': r'Tel[efone]*[:\s]*(\(?\d{2}\)?\s*\d{4,5}[-\s]?\d{4})',
                'status': r'Situação[:\s]*([^\n\r]+)',
                'city': r'Município[:\s]*([^\n\r]+)',
                'state': r'Estado[:\s]*([^\n\r]+)',
            }
            
            for field, pattern in patterns.items():
                match = re.search(pattern, page_text, re.IGNORECASE)
                if match:
                    value = match.group(1).strip()
                    if field == 'company':
                        company_data['name'] = value
                        company_data['company'] = value
                    else:
                        company_data[field] = value
            
            return company_data if company_data.get('company') or company_data.get('cnpj') else None
            
        except Exception as e:
            logger.error(f"❌ Erro ao extrair dados detalhados de {url}: {e}")
            return None

    def search_by_filters(self, filters: Dict) -> List[Dict]:
        """
        Busca com filtros específicos
        
        Args:
            filters: Dict com filtros (estado, cidade, cnae, porte, etc)
            
        Returns:
            Lista de empresas
        """
        return self.advanced_search(
            query=filters.get('query', ''),
            estado=filters.get('estado', ''),
            cidade=filters.get('cidade', ''),
            cnae=filters.get('cnae', ''),
            situacao=filters.get('situacao', 'ATIVA'),
            porte=filters.get('porte', ''),
            max_results=filters.get('max_results', 20)
        )

# Função principal para integração
def scrape_casa_dos_dados_advanced(query: str, filters: Dict = None, max_results: int = 20) -> List[Dict]:
    """
    Função principal para busca avançada no Casa dos Dados
    
    Args:
        query: Termo de busca
        filters: Filtros adicionais (estado, cidade, cnae, etc)
        max_results: Máximo de resultados
        
    Returns:
        Lista de empresas encontradas
    """
    scraper = CasaDosDadosAdvancedScraper()
    
    if filters:
        filters['query'] = query
        filters['max_results'] = max_results
        return scraper.search_by_filters(filters)
    else:
        return scraper.advanced_search(query=query, max_results=max_results)

# Teste
if __name__ == '__main__':
    # Teste básico
    print("🧪 Testando busca avançada...")
    
    scraper = CasaDosDadosAdvancedScraper()
    
    # Teste 1: Busca por termo
    results = scraper.advanced_search("engenharia", max_results=3)
    print(f"📊 Encontradas {len(results)} empresas de engenharia")
    
    # Teste 2: Busca com filtros
    filters = {
        'query': 'restaurante',
        'estado': 'SP',
        'cidade': 'São Paulo',
        'max_results': 2
    }
    results_filtered = scraper.search_by_filters(filters)
    print(f"🍽️ Encontrados {len(results_filtered)} restaurantes em SP")
    
    # Mostrar primeiro resultado
    if results:
        first = results[0]
        print(f"\n🏢 Primeira empresa:")
        print(f"   Nome: {first.get('company', 'N/A')}")
        print(f"   CNPJ: {first.get('cnpj', 'N/A')}")
        print(f"   Email: {first.get('email', 'N/A')}")
        print(f"   Telefone: {first.get('phone', 'N/A')}")