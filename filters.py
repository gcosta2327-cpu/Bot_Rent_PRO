"""
🛡️ FILTROS E VALIDAÇÕES
Estrutura plana
"""

import config
import re

def eh_vip(user_id):
    """Verifica VIP"""
    return user_id in config.USUARIOS_VIP

def eh_admin(user_id):
    """Verifica admin"""
    return user_id in config.ADMIN_USER_IDS

def validar_anuncio(anuncio):
    """Limpa e valida anúncio"""
    if not anuncio.get('fonte'):
        anuncio['fonte'] = 'Desconhecido'
    
    # Preço
    preco = anuncio.get('preco')
    if preco:
        try:
            anuncio['preco'] = int(preco)
        except:
            anuncio['preco'] = None
    
    # Tipo
    tipo = anuncio.get('tipo')
    if not tipo or tipo == 'N/A':
        anuncio['tipo'] = 'Não informado'
    else:
        anuncio['tipo'] = tipo.lower()
    
    # Bairro
    bairro = anuncio.get('bairro')
    if not bairro or bairro == 'N/A':
        anuncio['bairro'] = 'Não informado'
    else:
        anuncio['bairro'] = bairro.title()
    
    # Título e descrição
    if anuncio.get('titulo') == 'N/A':
        anuncio['titulo'] = ''
    if anuncio.get('descricao') == 'N/A':
        anuncio['descricao'] = ''
    
    # Link
    if not anuncio.get('link') or anuncio.get('link') == 'N/A':
        anuncio['link'] = None
    
    return anuncio

def eh_golpe(anuncio):
    """Detecta golpes"""
    preco = anuncio.get('preco')
    texto = f"{anuncio.get('titulo', '')} {anuncio.get('descricao', '')}".lower()
    
    # Preço suspeito
    if preco and preco < config.PRECO_GOLPE_MIN:
        return True
    
    # Palavras suspeitas
    if any(palavra in texto for palavra in config.PALAVRAS_GOLPE):
        return True
    
    return False

def remover_duplicatas(anuncios):
    """Remove duplicados"""
    vistos = set()
    unicos = []
    
    for anuncio in anuncios:
        preco = anuncio.get('preco', 0)
        bairro = anuncio.get('bairro', '').lower()
        tipo = anuncio.get('tipo', '').lower()
        
        assinatura = f"{preco}_{bairro}_{tipo}"
        
        if assinatura not in vistos:
            vistos.add(assinatura)
            unicos.append(anuncio)
    
    return unicos

def aplicar_filtros(anuncios, filtros):
    """Aplica filtros do usuário"""
    filtrados = []
    
    preco_max = filtros.get('preco_max', config.PRECO_MAX_PADRAO)
    tipos = filtros.get('tipos', ['quarto', 'apartamento', 'studio'])
    bairros = filtros.get('bairros', [])
    
    for anuncio in anuncios:
        # Preço
        preco = anuncio.get('preco')
        if preco and preco > preco_max:
            continue
        
        # Tipo
        tipo = anuncio.get('tipo', '').lower()
        if tipo and tipo not in tipos and tipo != 'não informado':
            continue
        
        # Bairro
        if bairros:
            bairro = anuncio.get('bairro', '').lower()
            if not any(b.lower() in bairro for b in bairros):
                continue
        
        filtrados.append(anuncio)
    
    return filtrados

def processar_resultados(anuncios, filtros_usuario=None):
    """Pipeline completo"""
    # Validar
    anuncios = [validar_anuncio(a) for a in anuncios]
    
    # Remover duplicatas
    anuncios = remover_duplicatas(anuncios)
    
    # Filtrar golpes
    anuncios = [a for a in anuncios if not eh_golpe(a)]
    
    # Aplicar filtros
    if filtros_usuario:
        anuncios = aplicar_filtros(anuncios, filtros_usuario)
    
    # Ordenar por preço
    anuncios = sorted(anuncios, key=lambda x: x.get('preco') or 999999)
    
    return anuncios
