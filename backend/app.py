#!/usr/bin/env python3
"""
GLEADS - Extrator de Leads
Aplicação principal Flask
"""

import os
import json
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
import logging

from extractors.email_extractor import extract_emails
from extractors.phone_extractor import extract_phones
from database.database import init_db
from database.crud import save_lead
from database.database import SessionLocal
from database.models import Lead
from scrapers.casadosdados_advanced_scraper import scrape_casa_dos_dados_advanced

# Inicializar banco
init_db()

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Na função simulate_search_results:
def simulate_search_results(query, source, max_results, filters=None):
    """Scraper real baseado na fonte"""
    
    if source == 'casa_dos_dados':
        try:
            results = scrape_casa_dos_dados_advanced(query, filters, max_results)
            return results
        except Exception as e:
            logger.error(f"❌ Erro no Casa dos Dados: {e}")

# Criar app Flask
app = Flask(__name__, 
           template_folder='../frontend/templates',
           static_folder='../frontend/static')
CORS(app)

# Configurações
app.config['SECRET_KEY'] = 'gleads-secret-key-2024'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

# Histórico de buscas em memória (ainda usaremos lista para isso)
search_history = []

@app.route('/')
def index():
    """Página inicial"""
    return render_template('index.html')

@app.route('/api/search-advanced', methods=['POST'])
def search_leads_advanced():
    """API para busca avançada com filtros"""
    try:
        data = request.get_json()
        query = data.get('query', '').strip()
        source = data.get('source', 'google')
        max_results = data.get('max_results', 50)
        filters = data.get('filters', {})
        
        if not query:
            return jsonify({'error': 'Query não pode estar vazia'}), 400
        
        logger.info(f"🔍 Busca avançada: {query} | Filtros: {filters}")
        
        # Salvar no histórico
        search_entry = {
            'id': len(search_history) + 1,
            'query': query,
            'source': source,
            'filters': filters,
            'max_results': max_results,
            'timestamp': datetime.now().isoformat(),
            'status': 'processing'
        }
        search_history.append(search_entry)
        
        # Usar scraper avançado
        if source == 'casa_dos_dados':
            from scrapers.casadosdados_advanced_scraper import scrape_casa_dos_dados_advanced
            results = scrape_casa_dos_dados_advanced(query, filters, max_results)
        else:
            # Para outras fontes, usar o método normal
            results = simulate_search_results(query, source, max_results)
        
        # Salvar no banco
        for result in results:
            result['search_id'] = search_entry['id']
            result['date'] = datetime.now().isoformat()
            save_lead(result)
        
        # Atualizar status da busca
        search_entry['status'] = 'completed'
        search_entry['results_count'] = len(results)
        
        return jsonify({
            'success': True,
            'search_id': search_entry['id'],
            'results': results,
            'total_found': len(results),
            'filters_applied': filters
        })
        
    except Exception as e:
        logger.error(f"❌ Erro na busca avançada: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/dashboard')
def dashboard():
    """Dashboard principal"""
    session = SessionLocal()
    total_leads = session.query(Lead).count()
    leads_today = session.query(Lead).filter(Lead.date >= datetime.utcnow().date()).count()
    session.close()

    stats = {
        'total_leads': total_leads,
        'total_searches': len(search_history),
        'leads_today': leads_today,
        'success_rate': 85.5  # Mock por enquanto
    }
    return render_template('dashboard.html', stats=stats)

@app.route('/api/search', methods=['POST'])
def search_leads():
    """API para buscar leads"""
    try:
        data = request.get_json()
        query = data.get('query', '').strip()
        source = data.get('source', 'google')  # google, linkedin, text
        max_results = data.get('max_results', 50)
        
        if not query:
            return jsonify({'error': 'Query não pode estar vazia'}), 400
        
        logger.info(f"🔍 Nova busca: {query} no {source}")
        
        # Salvar no histórico
        search_entry = {
            'id': len(search_history) + 1,
            'query': query,
            'source': source,
            'max_results': max_results,
            'timestamp': datetime.now().isoformat(),
            'status': 'processing'
        }
        search_history.append(search_entry)
        
        # Por enquanto, vamos simular alguns resultados
        # Depois vamos chamar os scrapers reais
        mock_results = simulate_search_results(query, source, max_results)
        
        # Salvar no banco
        for result in mock_results:
            result['search_id'] = search_entry['id']
            result['date'] = datetime.now().isoformat()
            save_lead(result)
        
        # Atualizar status da busca
        search_entry['status'] = 'completed'
        search_entry['results_count'] = len(mock_results)
        
        return jsonify({
            'success': True,
            'search_id': search_entry['id'],
            'results': mock_results,
            'total_found': len(mock_results)
        })
        
    except Exception as e:
        logger.error(f"❌ Erro na busca: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/extract-text', methods=['POST'])
def extract_from_text():
    """Extrair leads de texto colado"""
    try:
        data = request.get_json()
        text = data.get('text', '').strip()
        
        if not text:
            return jsonify({'error': 'Texto não pode estar vazio'}), 400
        
        logger.info(f"📝 Extraindo leads de texto ({len(text)} chars)")
        
        emails = extract_emails(text)
        phones = extract_phones(text)
        
        results = []
        for email in emails:
            lead_data = {
                'email': email,
                'source': 'text_extraction',
                'date': datetime.now().isoformat()
            }
            save_lead(lead_data)
            results.append(lead_data)
        
        for phone in phones:
            lead_data = {
                'phone': phone,
                'source': 'text_extraction',
                'date': datetime.now().isoformat()
            }
            save_lead(lead_data)
            results.append(lead_data)
        
        return jsonify({
            'success': True,
            'results': results,
            'total_found': len(results),
            'emails_found': len(emails),
            'phones_found': len(phones)
        })
        
    except Exception as e:
        logger.error(f"❌ Erro na extração: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/leads')
def get_leads():
    """Obter todos os leads com paginação do banco"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)

    session = SessionLocal()
    query = session.query(Lead)
    total = query.count()
    leads = query.offset((page -1) * per_page).limit(per_page).all()
    session.close()

    leads_list = []
    for lead in leads:
        leads_list.append({
            'id': lead.id,
            'name': lead.name,
            'email': lead.email,
            'phone': lead.phone,
            'company': lead.company,
            'website': lead.website,
            'source': lead.source,
            'date': lead.date.isoformat() if lead.date else None
        })
    
    return jsonify({
        'leads': leads_list,
        'total': total,
        'page': page,
        'per_page': per_page,
        'total_pages': (total + per_page -1)//per_page
    })

@app.route('/api/export')
def export_leads():
    """Exportar leads para CSV"""
    try:
        import csv
        import io

        session = SessionLocal()
        leads = session.query(Lead).all()
        session.close()

        if not leads:
            return jsonify({'error': 'Nenhum lead para exportar'}), 400
        
        output = io.StringIO()
        writer = csv.writer(output)

        headers = ['ID', 'Nome', 'Email', 'Telefone', 'Empresa', 'Site', 'Fonte', 'Data']
        writer.writerow(headers)

        for lead in leads:
            writer.writerow([
                lead.id,
                lead.name or '',
                lead.email or '',
                lead.phone or '',
                lead.company or '',
                lead.website or '',
                lead.source or '',
                lead.date.strftime('%Y-%m-%d %H:%M:%S') if lead.date else ''
            ])

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"leads_export_{timestamp}.csv"
        filepath = os.path.join('data', 'exports', filename)

        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            f.write(output.getvalue())

        return send_file(filepath, as_attachment=True, download_name=filename)

    except Exception as e:
        logger.error(f"❌ Erro na exportação: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/stats')
def get_stats():
    """Estatísticas gerais"""
    today = str(datetime.now().date())
    session = SessionLocal()
    total_leads = session.query(Lead).count()
    session.close()

    stats = {
        'total_leads': total_leads,
        'total_searches': len(search_history),
        'leads_today': total_leads,  # Pode ajustar para leads filtrados por data em utc
        'sources': {},
        'recent_searches': search_history[-5:] if search_history else []
    }

    # Para contar por fonte, uma query mais complexa seria ideal, mas deixamos mock por ora

    return jsonify(stats)

def simulate_search_results(query, source, max_results):
    """Simular resultados (depois vamos usar scrapers reais)"""
    mock_results = []

    base_companies = [
        "TechSolução Ltda", "Digital Marketing Pro", "Consultoria Beta",
        "Inovação Systems", "WebDesign Master", "DataAnalytics Corp"
    ]

    for i in range(min(6, max_results)):
        company = base_companies[i % len(base_companies)]
        domain = company.lower().replace(" ", "").replace("ltda", "").replace("corp", "") + ".com.br"

        result = {
            'id': None,  # id será gerado pelo banco
            'name': f"{company} - {query.title()}",
            'email': f"contato@{domain}",
            'phone': f"(11) 9{1000 + i:04d}-{5000 + i:04d}",
            'company': company,
            'website': f"https://{domain}",
            'source': source,
            'date': datetime.now().isoformat(),
            'confidence': round(85 + (i * 2), 1)
        }
        mock_results.append(result)

    return mock_results


@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint não encontrado'}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Erro interno do servidor'}), 500


if __name__ == '__main__':
    print("🚀 GLEADS Extractor iniciando...")
    print("📊 Dashboard: http://localhost:5000")
    print("🔍 API: http://localhost:5000/api/")

    app.run(debug=True, host='0.0.0.0', port=5000)
