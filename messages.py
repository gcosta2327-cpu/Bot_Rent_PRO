"""
📱 FORMATAÇÃO DE MENSAGENS
Estrutura plana
"""

import config

def formatar_anuncio(anuncio, index=None):
    """Formata anúncio com todas as features"""
    
    tipo = anuncio.get('tipo', 'Não informado')
    preco = anuncio.get('preco')
    bairro = anuncio.get('bairro', 'Não informado')
    fonte = anuncio.get('fonte', 'Desconhecido')
    link = anuncio.get('link')
    descricao = anuncio.get('descricao', '')
    titulo = anuncio.get('titulo', '')
    
    emoji_tipo = config.EMOJI_TIPO.get(tipo, '📦')
    emoji_fonte = config.EMOJI_FONTE.get(fonte, '📌')
    
    # 👑 Detector Dono Direto
    badge_dono = ""
    texto = f"{titulo} {descricao}".lower()
    if any(p in texto for p in config.PALAVRAS_DONO_DIRETO):
        badge_dono = "👑 *DIRETO COM O DONO / SEM TAXA*\n"
    
    # 🚻 Gênero
    genero = ""
    if any(p in texto for p in config.PALAVRAS_AMBOS):
        genero = "🚻 Ambos os gêneros\n"
    elif any(p in texto for p in config.PALAVRAS_MASCULINO):
        genero = "👨 Preferência: Masculino\n"
    elif any(p in texto for p in config.PALAVRAS_FEMININO):
        genero = "👩 Preferência: Feminino\n"
    
    # 💵 Cálculo entrada
    entrada = ""
    if preco and preco > 0:
        entrada = f"\n💵 *Para entrar:* ~${int(preco * 2):,} (1º + Depósito)"
    
    # 📍 Google Maps
    link_mapa = ""
    if bairro != "Não informado":
        query = f"{bairro}, New York, NY".replace(' ', '+')
        link_mapa = f"https://www.google.com/maps/search/?api=1&query={query}"
    
    # Montar mensagem
    msg = badge_dono
    if index:
        msg += f"*{index}.* "
    
    msg += f"{emoji_tipo} *{tipo.title()}* - "
    msg += f"${preco:,}/mês\n" if preco else "Preço não informado\n"
    msg += f"📍 {bairro}\n"
    msg += f"{emoji_fonte} {fonte}\n"
    msg += genero
    
    if link:
        msg += f"🔗 [Ver Anúncio]({link})\n"
    if link_mapa:
        msg += f"📍 [Ver no Mapa]({link_mapa})\n"
    
    if titulo.strip():
        msg += f"\n_{titulo[:80]}..._\n" if len(titulo) > 80 else f"\n_{titulo}_\n"
    
    msg += entrada
    return msg

def mensagem_resumo(resultados):
    """Resumo da busca"""
    total = len(resultados)
    
    if total == 0:
        return "😕 *Nenhum anúncio encontrado*\n\nTente ajustar os filtros!"
    
    # Contar por fonte
    fontes = {}
    diretos = 0
    for r in resultados:
        fonte = r.get('fonte', 'Desconhecido')
        fontes[fonte] = fontes.get(fonte, 0) + 1
        
        texto = f"{r.get('titulo', '')} {r.get('descricao', '')}".lower()
        if any(p in texto for p in config.PALAVRAS_DONO_DIRETO):
            diretos += 1
    
    msg = f"✅ *Busca Concluída!*\n\n"
    msg += f"📊 Total: *{total} anúncios*\n"
    if diretos > 0:
        msg += f"👑 {diretos} direto com dono!\n"
    msg += "\n*Por fonte:*\n"
    
    for fonte, count in sorted(fontes.items(), key=lambda x: x[1], reverse=True):
        emoji = config.EMOJI_FONTE.get(fonte, '📌')
        msg += f"{emoji} {fonte}: {count}\n"
    
    msg += f"\n🏆 *Top 5 Mais Baratos:*\n\n"
    
    top_5 = sorted(resultados, key=lambda x: x.get('preco', 9999))[:5]
    for i, anuncio in enumerate(top_5, 1):
        msg += formatar_anuncio(anuncio, i) + "\n"
    
    return msg

def mensagem_nao_vip(user_id):
    """Bloqueio para não-VIPs"""
    codigo = f"REF{user_id}"
    return config.MENSAGEM_VENDA.format(
        preco=config.PRECO_MENSAL,
        dias=config.DIAS_GRATIS_POR_INDICACAO,
        codigo=codigo
    )

def mensagem_bem_vindo(nome, filtros):
    """Boas-vindas VIP"""
    return f"""
🏠 *Bem-vindo, {nome}!*

Seu assistente para aluguéis em NY.

*Filtros atuais:*
💰 Até ${filtros['preco_max']}
🏠 {', '.join(filtros['tipos'])}

✨ *Novidades:*
• 👑 Detecta direto com dono
• 📍 Links para mapa
• 💵 Calcula entrada
• 🚻 Identifica gênero
"""
