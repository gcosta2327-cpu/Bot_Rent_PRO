"""
🤖 BOT PROFISSIONAL DE ALUGUÉIS
Estrutura plana - SEM subpastas
"""

import logging
from pathlib import Path
from telegram import Update
from telegram.ext import Application, CommandHandler, CallbackQueryHandler

# Imports DIRETOS - estrutura plana!
import config
import handlers

# ====================
# LOGGING
# ====================

Path("data/logs").mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    handlers=[
        logging.FileHandler('data/logs/bot.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# ====================
# MAIN
# ====================

def main():
    """Inicia o bot"""
    
    print("=" * 60)
    print("🤖 BOT PROFISSIONAL DE ALUGUÉIS")
    print("=" * 60)
    
    # Validar config
    erros = config.validar_config()
    if erros:
        print("\n❌ ERROS:")
        for erro in erros:
            print(f"   {erro}")
        print("\n💡 Edite config.py e tente novamente.")
        return
    
    print(f"\n👑 {len(config.USUARIOS_VIP)} usuários VIP")
    print(f"📍 Cidade: {config.CIDADE_PRINCIPAL.title()}")
    print(f"💰 Preço máx: ${config.PRECO_MAX_PADRAO}")
    
    print(f"\n📡 FONTES ATIVAS:")
    for fonte, ativo in config.FONTES_ATIVAS.items():
        status = "✅" if ativo else "⬜"
        print(f"   {status} {fonte.title()}")
    
    if config.TELEGRAM_BOT_TOKEN == "SEU_TOKEN_AQUI":
        print("\n❌ ERRO: Configure TELEGRAM_BOT_TOKEN em config.py!")
        return
    
    # Criar aplicação
    app = Application.builder().token(config.TELEGRAM_BOT_TOKEN).build()
    
    # ====================
    # REGISTRAR HANDLERS
    # ====================
    
    # Comando /start
    app.add_handler(CommandHandler("start", handlers.start))
    
    # Callbacks
    app.add_handler(CallbackQueryHandler(handlers.start, pattern='^menu$'))
    app.add_handler(CallbackQueryHandler(handlers.buscar_agora, pattern='^buscar$'))
    app.add_handler(CallbackQueryHandler(handlers.ver_todos, pattern='^ver_todos$'))
    app.add_handler(CallbackQueryHandler(handlers.navegar_pagina, pattern='^pag_'))
    app.add_handler(CallbackQueryHandler(handlers.mostrar_filtros, pattern='^filtros$'))
    app.add_handler(CallbackQueryHandler(handlers.mostrar_stats, pattern='^stats$'))
    app.add_handler(CallbackQueryHandler(handlers.mostrar_ajuda, pattern='^ajuda$'))
    app.add_handler(CallbackQueryHandler(handlers.mostrar_admin, pattern='^admin$'))
    
    print("\n✅ Bot iniciado!")
    print("📱 Abra o Telegram e envie /start")
    print("\n🔧 Handlers registrados:")
    print("   ✅ /start")
    print("   ✅ Buscar")
    print("   ✅ Ver Todos + Paginação")
    print("   ✅ Filtros")
    print("   ✅ Estatísticas")
    print("   ✅ Ajuda")
    print("   ✅ Admin")
    print("\n" + "=" * 60)
    print("🚀 Bot rodando! Ctrl+C para parar.\n")
    
    # Iniciar
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Bot encerrado.")
    except Exception as e:
        logger.error(f"Erro fatal: {e}", exc_info=True)
        print(f"\n❌ Erro: {e}")
