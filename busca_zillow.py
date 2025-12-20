"""
🏢 MÓDULO DE BUSCA NO ZILLOW
Anúncios profissionais e verificados

VANTAGENS:
- Profissional e confiável
- Fotos de qualidade
- Informações completas
- Sem golpes
- API bem estruturada
"""

import requests
from bs4 import BeautifulSoup
import re
from datetime import datetime
import json

# Importar configurações centralizadas
from config import CIDADE_PRINCIPAL as CIDADE_PADRAO

# Cidades/regiões disponíveis no Zillow
CIDADES_ZILLOW = {
    'newyork': 'new-york-ny',
    'brooklyn': 'brooklyn-new-york-ny',
    'queens': 'queens-new-york-ny',
    'bronx': 'bronx-new-york-ny',
    'manhattan': 'manhattan-new-york-ny',
    'boston': 'boston-ma',
    'miami': 'miami-fl',
    'losangeles': 'los-angeles-ca',
    'chicago': 'chicago-il',
    'seattle': 'seattle-wa',
    'sanfrancisco': 'san-francisco-ca'
}

# ====================
# 🔍 FUNÇÕES DE BUSCA
# ====================

def buscar_zillow(cidade=None, filtros=None, limite=50):
    """
    Busca anúncios de aluguel no Zillow
    
    Args:
        cidade: código da cidade
        filtros: dict com preco_max, tipos, etc
        limite: máximo de resultados
    
    Returns:
        Lista de anúncios
    """
    cidade = cidade or CIDADE_PADRAO
    cidade_slug = CIDADES_ZILLOW.get(cidade, cidade)
    
    if filtros is None:
        filtros = {'preco_max': 1500, 'tipos': ['quarto', 'apartamento', 'studio']}
    
    print(f"\n🏢 Buscando no Zillow ({cidade})...")
    
    try:
        # URL de busca do Zillow
        # Zillow tem estrutura consistente
        base_url = f"https://www.zillow.com/{cidade_slug}/rentals/"
        
        # Parâmetros de busca
        params = {
            'searchQueryState': json.dumps({
                'pagination': {},
                'isMapVisible': False,
                'mapBounds': {},
                'filterState': {
                    'price': {'max': filtros['preco_max']},
                    'monthlyPayment': {'max': filtros['preco_max']},
                    'isForRent': {'value': True},
                    'isForSaleByAgent': {'value': False},
                    'isForSaleByOwner': {'value': False},
                    'isNewConstruction': {'value': False},
                    'isComingSoon': {'value': False},
                    'isAuction': {'value': False},
                    'isForSaleForeclosure': {'value': False}
                },
                'isListVisible': True
            })
        }
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
        
        # Fazer requisição
        response = requests.get(base_url, headers=headers, timeout=15)
        
        if response.status_code != 200:
            print(f"  ⚠️  Status {response.status_code}")
            return []
        
        # Parse HTML
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Zillow usa JSON embutido na página
        resultados = extrair_zillow_json(soup, filtros, limite)
        
        if not resultados:
            # Fallback: extrair dos cards HTML
            resultados = extrair_zillow_cards(soup, filtros, limite)
        
        print(f"  ✅ {len(resultados)} anúncios encontrados")
        return resultados
    
    except Exception as e:
        print(f"  ❌ Erro: {e}")
        return []

def extrair_zillow_json(soup, filtros, limite):
    """
    Extrai dados do JSON embutido na página
    Zillow carrega dados via JavaScript em tag <script>
    """
    resultados = []
    
    try:
        # Procurar script com dados JSON
        scripts = soup.find_all('script', type='application/json')
        
        for script in scripts:
            if 'listResults' in script.string or 'mapResults' in script.string:
                try:
                    data = json.loads(script.string)
                    
                    # Navegar na estrutura do JSON
                    # A estrutura pode variar, então tentamos vários caminhos
                    listings = []
                    
                    # Tentar diferentes paths
                    if 'cat1' in data and 'searchResults' in data['cat1']:
                        listings = data['cat1']['searchResults'].get('listResults', [])
                    
                    if 'searchResults' in data:
                        listings = data['searchResults'].get('listResults', [])
                    
                    # Processar listings
                    for listing in listings[:limite]:
                        anuncio = processar_listing_zillow(listing)
                        if anuncio and passar_filtros_zillow(anuncio, filtros):
                            resultados.append(anuncio)
                
                except json.JSONDecodeError:
                    continue
    
    except Exception as e:
        pass
    
    return resultados

def extrair_zillow_cards(soup, filtros, limite):
    """
    Fallback: extrair dados dos cards HTML
    """
    resultados = []
    
    try:
        # Zillow usa article tags para listings
        cards = soup.find_all('article', limit=limite)
        
        for card in cards:
            try:
                anuncio = processar_card_zillow(card)
                if anuncio and passar_filtros_zillow(anuncio, filtros):
                    resultados.append(anuncio)
            except:
                continue
    
    except Exception as e:
        pass
    
    return resultados

def processar_listing_zillow(listing):
    """
    Processa um listing do JSON do Zillow
    """
    try:
        # Extrair campos principais
        zpid = listing.get('zpid') or listing.get('id')
        link = f"https://www.zillow.com/homedetails/{zpid}_zpid/"
        
        # Endereço
        address = listing.get('address', {})
        bairro = address.get('neighborhood') or address.get('city')
        
        # Preço
        price = listing.get('price')
        if isinstance(price, str):
            price = int(re.sub(r'[^\d]', '', price))
        
        # Tipo e bedrooms
        beds = listing.get('beds', 0)
        property_type = listing.get('hdpData', {}).get('homeInfo', {}).get('homeType', '')
        
        tipo = determinar_tipo_zillow(property_type, beds)
        
        # Imagens
        img_src = listing.get('imgSrc') or listing.get('carouselPhotos', [{}])[0].get('url')
        
        return {
            'fonte': 'Zillow',
            'titulo': f"{beds}BR {property_type} in {bairro}" if beds else f"{property_type} in {bairro}",
            'preco': price,
            'bairro': bairro,
            'tipo': tipo,
            'bedrooms': beds,
            'link': link,
            'data': datetime.now().isoformat(),
            'descricao': listing.get('statusText', ''),
            'tem_foto': bool(img_src),
            'img_url': img_src,
            'area_sqft': listing.get('area'),
            'verificado': True  # Zillow = verificado
        }
    
    except Exception as e:
        return None

def processar_card_zillow(card):
    """
    Processa um card HTML do Zillow
    """
    try:
        # Link
        link_tag = card.find('a', href=True)
        if not link_tag:
            return None
        
        link = link_tag['href']
        if not link.startswith('http'):
            link = f"https://www.zillow.com{link}"
        
        # Preço
        price_tag = card.find('span', {'data-test': 'property-card-price'})
        preco = None
        if price_tag:
            preco_text = price_tag.text
            preco_match = re.search(r'\$(\d+(?:,\d{3})*)', preco_text)
            if preco_match:
                preco = int(preco_match.group(1).replace(',', ''))
        
        # Info (beds, baths, sqft)
        info_tag = card.find('ul', {'class': 'StyledPropertyCardHomeDetailsList'})
        beds = None
        if info_tag:
            beds_tag = info_tag.find('li')
            if beds_tag:
                beds_text = beds_tag.text
                beds_match = re.search(r'(\d+)', beds_text)
                if beds_match:
                    beds = int(beds_match.group(1))
        
        # Endereço
        address_tag = card.find('address')
        bairro = address_tag.text if address_tag else None
        
        # Tipo
        tipo = determinar_tipo_zillow('', beds)
        
        # Imagem
        img_tag = card.find('img')
        img_url = img_tag.get('src') if img_tag else None
        
        return {
            'fonte': 'Zillow',
            'titulo': f"{beds}BR in {bairro}" if beds else f"Property in {bairro}",
            'preco': preco,
            'bairro': bairro,
            'tipo': tipo,
            'bedrooms': beds,
            'link': link,
            'data': datetime.now().isoformat(),
            'descricao': '',
            'tem_foto': bool(img_url),
            'img_url': img_url,
            'verificado': True
        }
    
    except Exception as e:
        return None

def determinar_tipo_zillow(property_type, beds):
    """
    Determina tipo de imóvel
    """
    property_type_lower = property_type.lower()
    
    if 'apartment' in property_type_lower or 'condo' in property_type_lower:
        if beds == 0:
            return 'studio'
        elif beds == 1:
            return 'apartamento'
        else:
            return 'apartamento'
    
    if 'house' in property_type_lower:
        return 'casa'
    
    # Baseado em bedrooms
    if beds == 0:
        return 'studio'
    elif beds == 1:
        return 'apartamento'
    else:
        return 'apartamento'

def passar_filtros_zillow(anuncio, filtros):
    """
    Aplica filtros
    """
    # Filtro de preço
    if anuncio['preco']:
        if anuncio['preco'] > filtros['preco_max']:
            return False
        if anuncio['preco'] < 200:
            return False
    else:
        return False
    
    # Filtro de tipo
    if filtros.get('tipos') and anuncio['tipo']:
        if anuncio['tipo'] not in filtros['tipos']:
            return False
    
    return True

# ====================
# 🔧 FUNÇÃO WRAPPER
# ====================

async def buscar_zillow_wrapper(filtros):
    """
    Função assíncrona para o bot principal
    """
    return buscar_zillow(CIDADE_PADRAO, filtros, limite=30)

# ====================
# 🧪 TESTE
# ====================

if __name__ == '__main__':
    print("🧪 TESTANDO BUSCA NO ZILLOW\n")
    
    filtros_teste = {
        'preco_max': 1500,
        'tipos': ['quarto', 'studio', 'apartamento']
    }
    
    resultados = buscar_zillow(CIDADE_PADRAO, filtros_teste, limite=10)
    
    print(f"\n📊 RESULTADOS: {len(resultados)}\n")
    print("="*70)
    
    for i, anuncio in enumerate(resultados[:5], 1):
        print(f"\n{i}. {anuncio['titulo']}")
        print(f"   💰 ${anuncio['preco']}/mês")
        
        if anuncio['bairro']:
            print(f"   📍 {anuncio['bairro']}")
        
        if anuncio['bedrooms']:
            print(f"   🛏️  {anuncio['bedrooms']} quartos")
        
        if anuncio.get('area_sqft'):
            print(f"   📐 {anuncio['area_sqft']} sqft")
        
        print(f"   ✅ Verificado")
        print(f"   🔗 {anuncio['link']}")
        print("   " + "-"*66)
    
    print("\n" + "="*70)
    print("✅ Teste concluído!")
    print("\n💡 Para usar no bot:")
    print("   from busca_zillow import buscar_zillow_wrapper")
    print("   resultados = await buscar_zillow_wrapper(filtros)")
