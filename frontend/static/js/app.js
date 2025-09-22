// GLEADS - JavaScript Principal
document.addEventListener('DOMContentLoaded', function() {
    console.log('🚀 GLEADS Extractor carregado!');
    
    // Elementos DOM
    const tabButtons = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');
    const loading = document.getElementById('loading');
    const resultsSection = document.getElementById('resultsSection');
    const resultsGrid = document.getElementById('resultsGrid');
    
    // Stats elements
    const totalLeads = document.getElementById('totalLeads');
    const totalSearches = document.getElementById('totalSearches');
    
    // Forms
    const googleSearchForm = document.getElementById('googleSearchForm');
    const linkedinSearchForm = document.getElementById('linkedinSearchForm');
    const textExtractionForm = document.getElementById('textExtractionForm');
    const casaDosDadosAdvancedForm = document.getElementById('casaDosDadosAdvancedForm');
    
    // Buttons
    const exportBtn = document.getElementById('exportBtn');
    const saveAllBtn = document.getElementById('saveAllBtn');
    
    // Estado da aplicação
    let currentResults = [];
    let currentSearch = null;
    
    // ========== TAB SWITCHING ==========
    tabButtons.forEach(button => {
        button.addEventListener('click', function() {
            const tabName = this.dataset.tab;
            switchTab(tabName);
        });
    });
    
    function switchTab(tabName) {
        // Remover classe active de todos
        tabButtons.forEach(btn => btn.classList.remove('active'));
        tabContents.forEach(content => content.classList.remove('active'));
        
        // Adicionar active no selecionado
        const activeButton = document.querySelector(`[data-tab="${tabName}"]`);
        const activeContent = document.getElementById(`${tabName}-tab`);
        
        if (activeButton && activeContent) {
            activeButton.classList.add('active');
            activeContent.classList.add('active');
        }
    }
    
    // ========== GOOGLE SEARCH ==========
    if (googleSearchForm) {
        googleSearchForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            const query = document.getElementById('googleQuery').value.trim();
            const maxResults = document.getElementById('googleMaxResults').value || 10;
            
            if (!query) {
                alert('Por favor, digite um termo de busca!');
                return;
            }
            
            performSearch({
                query: query,
                source: 'google',
                max_results: parseInt(maxResults)
            });
        });
    }
    
    // ========== LINKEDIN SEARCH ==========
    if (linkedinSearchForm) {
        linkedinSearchForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            const query = document.getElementById('linkedinQuery').value.trim();
            const maxResults = document.getElementById('linkedinMaxResults').value || 10;
            
            if (!query) {
                alert('Por favor, digite um termo de busca!');
                return;
            }
            
            performSearch({
                query: query,
                source: 'linkedin',
                max_results: parseInt(maxResults)
            });
        });
    }
    
    // ========== TEXT EXTRACTION ==========
    if (textExtractionForm) {
        textExtractionForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            const text = document.getElementById('textInput').value.trim();
            
            if (!text) {
                alert('Por favor, cole algum texto para extrair!');
                return;
            }
            
            extractFromText(text);
        });
    }
    
    // ========== CASA DOS DADOS ADVANCED ==========
    if (casaDosDadosAdvancedForm) {
        casaDosDadosAdvancedForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            const query = document.getElementById('casaDosDadosQuery').value.trim();
            const maxResults = document.getElementById('casaDosDadosMaxResults').value || 10;
            
            if (!query) {
                alert('Por favor, digite um termo de busca!');
                return;
            }
            
            // Coletar filtros avançados
            const filters = {
                estado: document.getElementById('casaDosDadosEstado').value,
                cidade: document.getElementById('casaDosDadosCidade').value,
                cnae: document.getElementById('casaDosDadosCnae').value,
                situacao: document.getElementById('casaDosDadosSituacao').value,
                porte: document.getElementById('casaDosDadosPorte').value
            };
            
            performAdvancedSearch({
                query: query,
                source: 'casa_dos_dados',
                max_results: parseInt(maxResults),
                filters: filters
            });
        });
    }
    
    // ========== SEARCH FUNCTIONS ==========
    async function performSearch(searchData) {
        try {
            showLoading('Buscando leads...');
            hideResults();
            
            console.log('🔍 Iniciando busca:', searchData);
            
            const response = await fetch('/api/search', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(searchData)
            });
            
            const data = await response.json();
            
            if (!response.ok) {
                throw new Error(data.error || 'Erro na busca');
            }
            
            console.log('✅ Busca concluída:', data);
            
            currentResults = data.results || [];
            currentSearch = searchData;
            
            displayResults(currentResults);
            updateStats();
            
            hideLoading();
            
        } catch (error) {
            console.error('❌ Erro na busca:', error);
            hideLoading();
            alert(`Erro na busca: ${error.message}`);
        }
    }
    
    async function performAdvancedSearch(searchData) {
        try {
            showLoading('Buscando no Casa dos Dados com filtros avançados...');
            hideResults();
            
            console.log('🔍 Busca avançada:', searchData);
            
            // Para busca avançada, vamos usar um endpoint específico ou adaptar o atual
            const response = await fetch('/api/search-advanced', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(searchData)
            });
            
            // Se o endpoint específico não existir, usar o padrão
            if (response.status === 404) {
                return performSearch(searchData);
            }
            
            const data = await response.json();
            
            if (!response.ok) {
                throw new Error(data.error || 'Erro na busca avançada');
            }
            
            console.log('✅ Busca avançada concluída:', data);
            
            currentResults = data.results || [];
            currentSearch = searchData;
            
            displayResults(currentResults);
            updateStats();
            
            hideLoading();
            
        } catch (error) {
            console.error('❌ Erro na busca avançada:', error);
            // Fallback para busca normal
            performSearch(searchData);
        }
    }
    
    async function extractFromText(text) {
        try {
            showLoading('Extraindo emails e telefones...');
            hideResults();
            
            console.log('📝 Extraindo de texto...');
            
            const response = await fetch('/api/extract-text', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ text: text })
            });
            
            const data = await response.json();
            
            if (!response.ok) {
                throw new Error(data.error || 'Erro na extração');
            }
            
            console.log('✅ Extração concluída:', data);
            
            currentResults = data.results || [];
            currentSearch = { source: 'text_extraction' };
            
            displayResults(currentResults);
            updateStats();
            
            hideLoading();
            
        } catch (error) {
            console.error('❌ Erro na extração:', error);
            hideLoading();
            alert(`Erro na extração: ${error.message}`);
        }
    }
    
    // ========== DISPLAY FUNCTIONS ==========
    function displayResults(results) {
        if (!results || results.length === 0) {
            resultsGrid.innerHTML = '<div class="no-results">Nenhum lead encontrado 😔</div>';
            showResults();
            return;
        }
        
        const resultsHTML = results.map(result => createResultCard(result)).join('');
        resultsGrid.innerHTML = resultsHTML;
        
        showResults();
        
        // Scroll suave para os resultados
        resultsSection.scrollIntoView({ behavior: 'smooth' });
    }
    
    function createResultCard(result) {
        const confidence = result.confidence || 85;
        const confidenceColor = confidence >= 90 ? 'success' : confidence >= 70 ? 'warning' : 'error';
        
        return `
            <div class="result-card" data-id="${result.id || Date.now()}">
                <div class="result-header">
                    <div class="result-title">${result.company || result.name || 'Empresa'}</div>
                    <div class="confidence-badge confidence-${confidenceColor}">${confidence}%</div>
                </div>
                
                <div class="result-details">
                    ${result.cnpj ? `
                        <div class="result-detail">
                            <i class="fas fa-id-card"></i>
                            <span>CNPJ: ${result.cnpj}</span>
                        </div>
                    ` : ''}
                    
                    ${result.email ? `
                        <div class="result-detail">
                            <i class="fas fa-envelope"></i>
                            <a href="mailto:${result.email}">${result.email}</a>
                        </div>
                    ` : ''}
                    
                    ${result.phone ? `
                        <div class="result-detail">
                            <i class="fas fa-phone"></i>
                            <a href="tel:${result.phone.replace(/\D/g, '')}">${result.phone}</a>
                        </div>
                    ` : ''}
                    
                    ${result.website ? `
                        <div class="result-detail">
                            <i class="fas fa-globe"></i>
                            <a href="${result.website}" target="_blank">${result.website}</a>
                        </div>
                    ` : ''}
                    
                    ${result.address ? `
                        <div class="result-detail">
                            <i class="fas fa-map-marker-alt"></i>
                            <span>${result.address}</span>
                        </div>
                    ` : ''}
                    
                    ${result.city && result.state ? `
                        <div class="result-detail">
                            <i class="fas fa-location-dot"></i>
                            <span>${result.city}, ${result.state}</span>
                        </div>
                    ` : ''}
                </div>
                
                <div class="result-footer">
                    <small class="source-badge">Fonte: ${getSourceName(result.source)}</small>
                    <div class="result-actions">
                        <button class="btn-copy" onclick="copyToClipboard('${result.email || result.phone || ''}')">
                            <i class="fas fa-copy"></i>
                        </button>
                        <button class="btn-whatsapp" onclick="openWhatsApp('${result.phone || ''}')">
                            <i class="fab fa-whatsapp"></i>
                        </button>
                    </div>
                </div>
            </div>
        `;
    }
    
    function getSourceName(source) {
        const sources = {
            'google': 'Google',
            'linkedin': 'LinkedIn',
            'casa_dos_dados': 'Casa dos Dados',
            'casa_dos_dados_advanced': 'Casa dos Dados (Avançada)',
            'text_extraction': 'Extração de Texto'
        };
        return sources[source] || source;
    }
    
    // ========== UTILITY FUNCTIONS ==========
    function showLoading(message = 'Carregando...') {
        if (loading) {
            loading.querySelector('p').textContent = message;
            loading.classList.remove('hidden');
        }
    }
    
    function hideLoading() {
        if (loading) {
            loading.classList.add('hidden');
        }
    }
    
    function showResults() {
        if (resultsSection) {
            resultsSection.classList.remove('hidden');
        }
    }
    
    function hideResults() {
        if (resultsSection) {
            resultsSection.classList.add('hidden');
        }
    }
    
    async function updateStats() {
        try {
            const response = await fetch('/api/stats');
            const stats = await response.json();
            
            if (totalLeads) totalLeads.textContent = stats.total_leads || 0;
            if (totalSearches) totalSearches.textContent = stats.total_searches || 0;
            
        } catch (error) {
            console.error('❌ Erro ao atualizar stats:', error);
        }
    }
    
    // ========== EXPORT & ACTIONS ==========
    if (exportBtn) {
        exportBtn.addEventListener('click', async function() {
            try {
                showLoading('Gerando arquivo CSV...');
                
                const response = await fetch('/api/export');
                
                if (!response.ok) {
                    throw new Error('Erro ao exportar');
                }
                
                const blob = await response.blob();
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = `leads_${new Date().toISOString().split('T')[0]}.csv`;
                document.body.appendChild(a);
                a.click();
                document.body.removeChild(a);
                window.URL.revokeObjectURL(url);
                
                hideLoading();
                
            } catch (error) {
                console.error('❌ Erro no export:', error);
                hideLoading();
                alert('Erro ao exportar arquivo');
            }
        });
    }
    
    // ========== GLOBAL FUNCTIONS (para onclick) ==========
    window.copyToClipboard = function(text) {
        if (!text) return;
        
        navigator.clipboard.writeText(text).then(() => {
            showToast('Copiado para a área de transferência!');
        }).catch(() => {
            // Fallback para browsers mais antigos
            const textarea = document.createElement('textarea');
            textarea.value = text;
            document.body.appendChild(textarea);
            textarea.select();
            document.execCommand('copy');
            document.body.removeChild(textarea);
            showToast('Copiado para a área de transferência!');
        });
    };
    
    window.openWhatsApp = function(phone) {
        if (!phone) return;
        
        const cleanPhone = phone.replace(/\D/g, '');
        const whatsappUrl = `https://wa.me/55${cleanPhone}`;
        window.open(whatsappUrl, '_blank');
    };
    
    function showToast(message) {
        // Criar toast simples
        const toast = document.createElement('div');
        toast.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: var(--success-color);
            color: white;
            padding: 1rem 2rem;
            border-radius: 8px;
            z-index: 9999;
            animation: slideIn 0.3s ease;
        `;
        toast.textContent = message;
        
        document.body.appendChild(toast);
        
        setTimeout(() => {
            toast.remove();
        }, 3000);
    }
    
    // ========== INICIALIZAÇÃO ==========
    // Atualizar stats ao carregar
    updateStats();
    
    // Auto-resize textarea
    const textInput = document.getElementById('textInput');
    if (textInput) {
        textInput.addEventListener('input', function() {
            this.style.height = 'auto';
            this.style.height = Math.min(this.scrollHeight, 300) + 'px';
        });
    }
    
    console.log('✅ GLEADS JavaScript inicializado com sucesso!');
});