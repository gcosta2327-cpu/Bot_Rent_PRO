"""
📋 MÓDULO DE BUSCA NO CRAIGSLIST
Melhor fonte de anúncios de aluguel nos EUA!

VANTAGENS:
- Maior quantidade de anúncios
- Atualizado constantemente
- Fácil de extrair dados
- Sem risco de ban
"""

import requests
from bs4 import BeautifulSoup
import re
from datetime import datetime
import time
import random

# Importar configurações centralizadas
from config import CIDADE_PRINCIPAL as CIDADE_PADRAO

# Cidades disponíveis no Craigslist
CIDADES = {
    'newyork': 'New York',
    'newjersey': 'New Jersey', 
    'boston': 'Boston',
    'miami': 'Miami',
    'losangeles': 'Los Angeles',
    'chicago': 'Chicago',
    'sfbay': 'San Francisco Bay Area',
    'seattle': 'Seattle',
    'washingtondc': 'Washington DC',
    'philadelphia': 'Philadelphia'
}

# ====================
# 🔍 FUNÇÕES DE BUSCA
# ====================

def buscar_craigslist(cidade=None, filtros=None, limite=50):
    """
    Busca anúncios no Craigslist
    
    Args:
        cidade: código da cidade (ex: 'newyork', 'boston')
        filtros: dict com preco_max, tipos, bairros
        limite: máximo de resultados
    
    Returns:
        Lista de anúncios
    """
    cidade = cidade or CIDADE_PADRAO
    
    if filtros is None:
        filtros = {'preco_max': 1500, 'tipos': ['quarto', 'apartamento', 'studio']}
    
    print(f"\n📋 Buscando no Craigslist {CIDADES.get(cidade, cidade)}...")
    
    # Construir URL de busca
    base_url = f'https://{cidade}.craigslist.org/search/hhh'
    
    params = {
        'max_price': filtros['preco_max'],
        'availabilityMode': 0,  # Disponível agora
        'bundleDuplicates': 1,   # Agrupar duplicatas
    }
    
    # Adicionar tipo de imóvel se especificado
    tipos_map = {
        'quarto': '4',      # Room/shared
        'apartamento': '1', # Apartment
        'casa': '6',        # House
        'studio': '1'       # Studio = apartment
    }
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    
    try:
        response = requests.get(base_url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        resultados = []
        
        # Craigslist tem estrutura consistente
        posts = soup.find_all('li', class_='cl-static-search-result')
        
        print(f"  📝 Encontrados {len(posts)} posts")
        
        for post in posts[:limite]:
            try:
                anuncio = extrair_dados_craigslist(post, cidade)
                
                if anuncio and passar_filtros_craigslist(anuncio, filtros):
                    resultados.append(anuncio)
            
            except Exception as e:
                continue
        
        print(f"  ✅ {len(resultados)} anúncios após filtros")
        return resultados
    
    except requests.exceptions.RequestException as e:
        print(f"  ❌ Erro na requisição: {e}")
        return []
    
    except Exception as e:
        print(f"  ❌ Erro: {e}")
        return []

def extrair_dados_craigslist(post, cidade):
    """
    Extrai dados estruturados de um post do Craigslist
    """
    try:
        # Link do anúncio
        link_tag = post.find('a')
        if not link_tag:
            return None
        
        link = link_tag.get('href', '')
        if not link.startswith('http'):
            link = f'https://{cidade}.craigslist.org{link}'
        
        # Título
        title_tag = post.find('div', class_='title')
        titulo = title_tag.text.strip() if title_tag else 'Sem título'
        
        # Preço
        price_tag = post.find('div', class_='price')
        preco = None
        if price_tag:
            preco_text = price_tag.text.strip()
            preco_match = re.search(r'\$(\d+(?:,\d{3})*)', preco_text)
            if preco_match:
                preco = int(preco_match.group(1).replace(',', ''))
        
        # Localização/Bairro
        location_tag = post.find('div', class_='location')
        bairro = None
        if location_tag:
            bairro = location_tag.text.strip()
        
        # Data de postagem
        time_tag = post.find('div', class_='date')
        data = datetime.now().isoformat()
        if time_tag:
            data_text = time_tag.text.strip()
            # Craigslist mostra "há X horas/dias"
            # Podemos deixar como está ou processar
        
        # Determinar tipo do imóvel baseado no título
        tipo = determinar_tipo_imovel(titulo)
        
        # Verificar se tem imagem
        img_tag = post.find('img')
        tem_foto = img_tag is not None
        
        # Extrair bedrooms se tiver
        meta_tag = post.find('div', class_='meta')
        bedrooms = None
        if meta_tag:
            br_match = re.search(r'(\d+)br', meta_tag.text.lower())
            if br_match:
                bedrooms = int(br_match.group(1))
        
        return {
            'fonte': 'Craigslist',
            'cidade': CIDADES.get(cidade, cidade),
            'titulo': titulo,
            'preco': preco,
            'bairro': bairro,
            'tipo': tipo,
            'bedrooms': bedrooms,
            'link': link,
            'data': data,
            'descricao': titulo[:200],
            'tem_foto': tem_foto,
            'contato': None,  # Precisa abrir o link para ver contato
            'verificado': True  # Craigslist é mais confiável
        }
    
    except Exception as e:
        return None

def determinar_tipo_imovel(titulo):
    """
    Determina tipo de imóvel baseado no título
    """
    titulo_lower = titulo.lower()
    
    # Ordem de prioridade (do mais específico para genérico)
    if 'studio' in titulo_lower or 'efficiency' in titulo_lower:
        return 'studio'
    
    if 'room' in titulo_lower or 'bedroom' in titulo_lower:
        # Verificar se é quarto compartilhado ou apartamento
        if 'share' in titulo_lower or 'shared' in titulo_lower:
            return 'quarto'
        elif re.search(r'\d+\s*br', titulo_lower):  # "2br" = apartamento
            return 'apartamento'
        else:
            return 'quarto'
    
    if 'apartment' in titulo_lower or 'apt' in titulo_lower:
        return 'apartamento'
    
    if 'house' in titulo_lower or 'home' in titulo_lower:
        return 'casa'
    
    if 'condo' in titulo_lower:
        return 'apartamento'
    
    return None

def passar_filtros_craigslist(anuncio, filtros):
    """
    Verifica se anúncio passa pelos filtros
    """
    # Filtro de preço
    if anuncio['preco']:
        if anuncio['preco'] > filtros['preco_max']:
            return False
        
        # Filtrar preços muito baixos (possíveis golpes)
        if anuncio['preco'] < 200:
            return False
    else:
        # Se não tem preço, rejeitar
        return False
    
    # Filtro de tipo
    if filtros.get('tipos') and anuncio['tipo']:
        if anuncio['tipo'] not in filtros['tipos']:
            return False
    
    # Filtro de bairro (se especificado)
    if filtros.get('bairros') and anuncio['bairro']:
        bairros_filtro = [b.lower() for b in filtros['bairros']]
        if not any(b in anuncio['bairro'].lower() for b in bairros_filtro):
            return False
    
    # Filtrar spam/golpes conhecidos
    titulo_lower = anuncio['titulo'].lower()
    palavras_suspeitas = [
        'crypto', 'bitcoin', 'investment', 'business opportunity',
        'work from home', 'make money', 'unlimited income'
    ]
    
    if any(palavra in titulo_lower for palavra in palavras_suspeitas):
        return False
    
    return True

def buscar_multiplas_cidades(cidades_list, filtros):
    """
    Busca em múltiplas cidades do Craigslist
    
    Args:
        cidades_list: lista de códigos de cidade (ex: ['newyork', 'boston'])
        filtros: filtros de busca
    
    Returns:
        Lista consolidada de anúncios
    """
    todos_resultados = []
    
    for cidade in cidades_list:
        resultados = buscar_craigslist(cidade, filtros)
        todos_resultados.extend(resultados)
        
        # Delay entre cidades para não sobrecarregar
        time.sleep(random.uniform(2, 4))
    
    return todos_resultados

# ====================
# 🔧 FUNÇÃO WRAPPER
# ====================

async def buscar_craigslist_wrapper(filtros):
    """
    Função assíncrona para ser chamada pelo bot principal
    """
    # Você pode buscar em múltiplas cidades próximas
    cidades_para_buscar = [
        CIDADE_PADRAO,
        # Adicione cidades próximas se quiser:
        # 'newjersey',  # Se estiver em NY
    ]
    
    if len(cidades_para_buscar) == 1:
        return buscar_craigslist(cidades_para_buscar[0], filtros)
    else:
        return buscar_multiplas_cidades(cidades_para_buscar, filtros)

# ====================
# 🧪 TESTE
# ====================

if __name__ == '__main__':
    print("🧪 TESTANDO BUSCA NO CRAIGSLIST\n")
    
    # Configurar filtros de teste
    filtros_teste = {
        'preco_max': 1200,
        'tipos': ['quarto', 'studio'],
        'bairros': []  # Vazio = todos
    }
    
    # Buscar
    resultados = buscar_craigslist(CIDADE_PADRAO, filtros_teste, limite=10)
    
    # Mostrar resultados
    print(f"\n📊 RESULTADOS: {len(resultados)} anúncios\n")
    print("="*70)
    
    for i, anuncio in enumerate(resultados, 1):
        print(f"\n{i}. {anuncio['titulo']}")
        print(f"   💰 ${anuncio['preco']}/mês")
        
        if anuncio['bairro']:
            print(f"   📍 {anuncio['bairro']}")
        
        if anuncio['tipo']:
            print(f"   🏠 Tipo: {anuncio['tipo'].title()}")
        
        if anuncio['bedrooms']:
            print(f"   🛏️  {anuncio['bedrooms']} quartos")
        
        print(f"   📸 Fotos: {'Sim' if anuncio['tem_foto'] else 'Não'}")
        print(f"   🔗 {anuncio['link']}")
        print("   " + "-"*66)
    
    print("\n" + "="*70)
    print("✅ Teste concluído!")
    print("\n💡 Para usar no bot:")
    print("   from busca_craigslist import buscar_craigslist_wrapper")
    print("   resultados = await buscar_craigslist_wrapper(filtros)")
