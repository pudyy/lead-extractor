"""
GLEADS - Extrator de Leads
Arquivo principal para iniciar a aplicação
"""

import os
import sys
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

# Adicionar o diretório backend ao path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

if __name__ == '__main__':
    try:
        from app import app
        print("🚀 Iniciando GLEADS Extractor...")
        print("📊 Dashboard disponível em: http://localhost:5000")
        print("🛑 Para parar: Ctrl+C")
        
        app.run(
            host='0.0.0.0',
            port=5000,
            debug=True,
            threaded=True
        )
    except ImportError:
        print("❌ Erro: Instale as dependências primeiro!")
        print("💡 Execute: pip install -r requirements.txt")
    except KeyboardInterrupt:
        print("\n👋 GLEADS encerrado pelo usuário!")
    except Exception as e:
        print(f"❌ Erro inesperado: {e}")