"""
🎮 HANDLERS DO BOT
Estrutura plana - todos os comandos
"""

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
import asyncio
import random

import config
import messages
import filters
from database import UserDatabase
from busca_craigslist import buscar_craigslist
from busca_zillow import buscar_zillow

# Database
user_db = UserDatabase()

# ====================
# BUSCA
# ====================

async def buscar_todas_fontes(filtros):
    """Busca em todas as fontes ativas"""
    print("\n🚀 Iniciando busca...")
    
    resultados = []
    
    # Craigslist
    if config.FONTES_ATIVAS.get('craigslist'):
        print("  📋 Buscando Craigslist...")
        await asyncio.sleep(random.uniform(2, 4))
        try:
            r = buscar_craigslist(config.CIDADE_PRINCIPAL, filtros, limite=200)
            resultados.extend(r)
            print(f"  ✅ Craigslist: {len(r)} anúncios")
        except Exception as e:
            print(f"  ❌ Craigslist erro: {e}")
    
    # Zillow
    if config.FONTES_ATIVAS.get('zillow'):
        print("  🏢 Buscando Zillow...")
        await asyncio.sleep(random.uniform(3, 5))
        try:
            r = buscar_zillow(config.CIDADE_PRINCIPAL, filtros, limite=100)
            resultados.extend(r)
            print(f"  ✅ Zillow: {len(r)} anúncios")
        except Exception as e:
            print(f"  ❌ Zillow erro: {e}")
    
    print(f"\n📊 TOTAL: {len(resultados)} anúncios brutos")
    return resultados

# ====================
# COMANDOS
# ====================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Comando /start"""
    user = update.effective_user
    user_id = user.id
    
    # Verificar VIP
    if not filters.eh_vip(user_id):
        msg = messages.mensagem_nao_vip(user_id)
        if update.message:
            await update.message.reply_text(msg, parse_mode=config.PARSE_MODE)
        else:
            await update.callback_query.edit_message_text(msg, parse_mode=config.PARSE_MODE)
        return
    
    # Usuário VIP
    user_data = user_db.get_or_create_user(user_id, user.first_name)
    
    keyboard = [
        [InlineKeyboardButton("🔍 Buscar Agora", callback_data='buscar')],
        [
            InlineKeyboardButton("⚙️ Filtros", callback_data='filtros'),
            InlineKeyboardButton("📊 Stats", callback_data='stats')
        ],
        [InlineKeyboardButton("ℹ️ Ajuda", callback_data='ajuda')]
    ]
    
    if filters.eh_admin(user_id):
        keyboard.append([InlineKeyboardButton("👑 Admin", callback_data='admin')])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    msg = messages.mensagem_bem_vindo(user.first_name, user_data['filtros'])
    
    if update.message:
        await update.message.reply_text(msg, reply_markup=reply_markup, parse_mode=config.PARSE_MODE)
    else:
        await update.callback_query.edit_message_text(msg, reply_markup=reply_markup, parse_mode=config.PARSE_MODE)

async def buscar_agora(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Buscar anúncios"""
    query = update.callback_query
    await query.answer()
    
    user_id = update.effective_user.id
    user_data = user_db.get_user(user_id)
    filtros = user_data['filtros']
    
    await query.edit_message_text(
        "🔄 *Buscando anúncios...*\n\nAguarde...",
        parse_mode=config.PARSE_MODE
    )
    
    # Buscar
    resultados = await buscar_todas_fontes(filtros)
    
    # Processar
    resultados = filters.processar_resultados(resultados, filtros)
    
    # Salvar
    user_db.save_search_results(user_id, resultados)
    
    # Mostrar
    if resultados:
        msg = messages.mensagem_resumo(resultados)
        keyboard = [
            [InlineKeyboardButton(f"📋 Ver Todos ({len(resultados)})", callback_data='ver_todos')],
            [
                InlineKeyboardButton("🔄 Buscar", callback_data='buscar'),
                InlineKeyboardButton("⚙️ Filtros", callback_data='filtros')
            ],
            [InlineKeyboardButton("⬅️ Menu", callback_data='menu')]
        ]
    else:
        msg = messages.mensagem_resumo([])
        keyboard = [
            [InlineKeyboardButton("⚙️ Filtros", callback_data='filtros')],
            [InlineKeyboardButton("🔄 Buscar", callback_data='buscar')],
            [InlineKeyboardButton("⬅️ Menu", callback_data='menu')]
        ]
    
    await query.edit_message_text(
        msg,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode=config.PARSE_MODE
    )

async def ver_todos(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Ver todos os resultados"""
    query = update.callback_query
    await query.answer()
    
    user_id = update.effective_user.id
    resultados = user_db.get_search_results(user_id)
    
    if not resultados:
        await query.edit_message_text(
            "❌ Nenhum resultado. Faça uma busca primeiro!",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🔍 Buscar", callback_data='buscar')
            ]])
        )
        return
    
    await mostrar_pagina(query, resultados, 0)

async def mostrar_pagina(query, resultados, pagina):
    """Mostra página de resultados"""
    por_pagina = 10
    inicio = pagina * por_pagina
    fim = inicio + por_pagina
    
    resultados_pagina = resultados[inicio:fim]
    total = len(resultados)
    total_paginas = (total + por_pagina - 1) // por_pagina
    
    msg = f"📋 *Todos os Anúncios* (Pág {pagina + 1}/{total_paginas})\n\n"
    
    for i, anuncio in enumerate(resultados_pagina, inicio + 1):
        msg += messages.formatar_anuncio(anuncio, i) + "\n"
    
    keyboard = []
    
    # Navegação
    nav = []
    if pagina > 0:
        nav.append(InlineKeyboardButton("⬅️ Anterior", callback_data=f'pag_{pagina-1}'))
    if fim < total:
        nav.append(InlineKeyboardButton("➡️ Próxima", callback_data=f'pag_{pagina+1}'))
    
    if nav:
        keyboard.append(nav)
    
    keyboard.append([
        InlineKeyboardButton("🔄 Buscar", callback_data='buscar'),
        InlineKeyboardButton("⬅️ Menu", callback_data='menu')
    ])
    
    await query.edit_message_text(
        msg,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode=config.PARSE_MODE,
        disable_web_page_preview=True
    )

async def navegar_pagina(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Navegar páginas"""
    query = update.callback_query
    await query.answer()
    
    pagina = int(query.data.split('_')[1])
    user_id = update.effective_user.id
    resultados = user_db.get_search_results(user_id)
    
    await mostrar_pagina(query, resultados, pagina)

async def mostrar_filtros(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Mostra filtros"""
    query = update.callback_query
    await query.answer()
    
    user_id = update.effective_user.id
    user_data = user_db.get_user(user_id)
    filtros = user_data['filtros']
    
    msg = f"""
⚙️ *Seus Filtros*

💰 Preço máximo: ${filtros['preco_max']}
🏠 Tipos: {', '.join(filtros['tipos'])}
📍 Bairros: {'Todos' if not filtros.get('bairros') else ', '.join(filtros['bairros'])}

_Ajustes em desenvolvimento!_
"""
    
    keyboard = [
        [InlineKeyboardButton("⬅️ Menu", callback_data='menu')]
    ]
    
    await query.edit_message_text(
        msg,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode=config.PARSE_MODE
    )

async def mostrar_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Mostra estatísticas"""
    query = update.callback_query
    await query.answer()
    
    user_id = update.effective_user.id
    user_data = user_db.get_user(user_id)
    
    msg = f"""
📊 *Suas Estatísticas*

🔍 Buscas: {user_data.get('total_buscas', 0)}
📅 Membro desde: {user_data.get('data_cadastro', '')[:10]}

_Continue usando para encontrar seu lar!_
"""
    
    keyboard = [
        [InlineKeyboardButton("⬅️ Menu", callback_data='menu')]
    ]
    
    await query.edit_message_text(
        msg,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode=config.PARSE_MODE
    )

async def mostrar_ajuda(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Ajuda"""
    query = update.callback_query
    await query.answer()
    
    msg = """
ℹ️ *Como Usar*

🔍 *Buscar:* Procura anúncios
⚙️ *Filtros:* Ajusta busca
📋 *Ver Todos:* Lista completa

✨ *Recursos:*
• 👑 Badge "Direto com Dono"
• 📍 Links Google Maps
• 💵 Cálculo de entrada
• 🚻 Detecção de gênero

_Boa sorte!_
"""
    
    keyboard = [
        [InlineKeyboardButton("⬅️ Menu", callback_data='menu')]
    ]
    
    await query.edit_message_text(
        msg,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode=config.PARSE_MODE
    )

async def mostrar_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin"""
    query = update.callback_query
    await query.answer()
    
    user_id = update.effective_user.id
    if not filters.eh_admin(user_id):
        await query.answer("❌ Acesso negado!", show_alert=True)
        return
    
    stats = user_db.get_admin_stats()
    
    msg = f"""
👑 *ADMIN PANEL*

👥 Usuários: {stats['total_users']}
💎 VIPs: {stats['total_vip']}
🔍 Buscas: {stats['buscas_total']}
💰 Receita/mês: ${stats['receita_mensal']}
"""
    
    keyboard = [
        [InlineKeyboardButton("⬅️ Menu", callback_data='menu')]
    ]
    
    await query.edit_message_text(
        msg,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode=config.PARSE_MODE
    )
