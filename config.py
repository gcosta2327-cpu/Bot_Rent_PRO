"""
⚙️ CONFIGURAÇÃO CENTRAL - BOT PROFISSIONAL
Todos os ajustes em um só lugar
"""

import os
from pathlib import Path

# ====================
# 📁 CAMINHOS
# ====================

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = DATA_DIR / "logs"

# Criar diretórios se não existirem
DATA_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

# ====================
# 🤖 TELEGRAM
# ====================

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "SEU_TOKEN_AQUI")
ADMIN_USER_IDS = [123456789]  # IDs dos admins

# ====================
# 👑 SISTEMA VIP
# ====================

USUARIOS_VIP = [
    123456789,  # Seu ID
]

VIP_DATABASE_FILE = DATA_DIR / "vip_users.json"

PRECO_MENSAL = 20
DIAS_GRATIS_POR_INDICACAO = 5

MENSAGEM_VENDA = """
🔒 *Acesso Exclusivo*

Este bot encontra as *melhores oportunidades* antes de todo mundo.

💰 *Assinatura:* ${preco}/mês
✨ *Benefícios:*
• Acesso a 5+ fontes premium
• Alertas em tempo real
• Filtros avançados
• Suporte prioritário

👤 *Como liberar:*
1. Envie ${preco} via [Seu método]
2. Mande comprovante
3. Acesso imediato!

🎁 *GANHE {dias} DIAS GRÁTIS* por indicação!
Seu código: `{codigo}`
"""

# ====================
# 🔍 FONTES
# ====================

FONTES_ATIVAS = {
    'craigslist': True,
    'zillow': True,
    'reddit': False,
    'marketplace': False,
}

LIMITE_RESULTADOS = {
    'craigslist': 200,  # Aumentado para evitar bug dos 103
    'zillow': 100,
    'reddit': 50,
}

# ====================
# 📍 LOCALIZAÇÃO
# ====================

CIDADE_PRINCIPAL = "newyork"
PRECO_MAX_PADRAO = 1500
PRECO_MIN_PADRAO = 200

# ====================
# 🛡️ SEGURANÇA
# ====================

USER_AGENTS = [
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
]

DELAY_MIN = 3
DELAY_MAX = 8

DELAYS_POR_FONTE = {
    'craigslist': (2, 5),
    'zillow': (3, 6),
    'marketplace': (10, 30),
}

# ====================
# 🚫 ANTI-GOLPE
# ====================

PALAVRAS_GOLPE = [
    'western union', 'moneygram', 'wire transfer',
    'pix antecipado', 'deposito antes', 'bitcoin',
]

PRECO_GOLPE_MIN = 150

# ====================
# 👔 DETECTOR DONO
# ====================

PALAVRAS_DONO_DIRETO = [
    'owner', 'no fee', 'direct', 'no broker',
    'propietario', 'dono', 'sem taxa',
]

# ====================
# 🚻 GÊNERO
# ====================

PALAVRAS_MASCULINO = ['homem', 'rapaz', 'male', 'man']
PALAVRAS_FEMININO = ['mulher', 'menina', 'female', 'woman']
PALAVRAS_AMBOS = ['ambos', 'both', 'any']

# ====================
# 🎨 VISUAL
# ====================

RESULTADOS_POR_PAGINA = 10
PARSE_MODE = "Markdown"

# Emojis
EMOJI_FONTE = {
    'Craigslist': '📋',
    'Zillow': '🏢',
    'Reddit': '🔴',
    'Facebook Marketplace': '📘',
    'Instagram': '📸',
}

EMOJI_TIPO = {
    'quarto': '🚪',
    'apartamento': '🏠',
    'studio': '🏢',
    'casa': '🏡',
}

# ====================
# 📝 LOGGING
# ====================

LOG_LEVEL = "INFO"
LOG_FILE = LOGS_DIR / "bot.log"

# ====================
# 📊 DATABASE
# ====================

USERS_DATA_FILE = DATA_DIR / "users_data.json"

# ====================
# ✅ VALIDAÇÃO
# ====================

def validar_config():
    """Verifica configurações essenciais"""
    erros = []
    
    if TELEGRAM_BOT_TOKEN == "SEU_TOKEN_AQUI":
        erros.append("❌ TELEGRAM_BOT_TOKEN não configurado!")
    
    if not USUARIOS_VIP:
        erros.append("⚠️  Lista USUARIOS_VIP está vazia!")
    
    return erros

if __name__ == '__main__':
    print("✅ Config carregado!")
    erros = validar_config()
    if erros:
        for e in erros:
            print(f"  {e}")
