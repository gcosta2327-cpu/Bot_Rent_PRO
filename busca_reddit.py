"""
🔴 MÓDULO DE BUSCA NO REDDIT
Comunidades ativas com anúncios de qualidade

VANTAGENS:
- Comunidade brasileira ativa
- Posts detalhados e honestos
- Moderação (menos golpes)
- API gratuita e oficial
"""

import praw
from datetime import datetime
import re

# Importar configurações centralizadas
from config import (
    REDDIT_CLIENT_ID,
    REDDIT_CLIENT_SECRET,
    REDDIT_USER_AGENT,
    CIDADE_PRINCIPAL as REGIAO
)

# Subreddits relevantes para busca de aluguel
SUBREDDITS = {
    'newyork': [
        'NYCapartments',
        'nycapartments',
        'AskNYC',
        'Brooklyn',
        'Queens',
        'Bronx',
        'Manhattan',
        'newyorkcity',
        'Yonkers'
    ],
    'boston': [
        'bostonhousing',
        'boston',
        'BostonApartments'
    ],
    'miami': [
        'Miami',
        'miamidade'
    ],
    'losangeles': [
        'LAlist',
        'AskLosAngeles',
        'losangeles'
    ],
    'chicago': [
        'chicagoapartments',
        'chicago'
    ],
    'geral': [
        'roomandboard',
        'RoommatesFinder',
        'housingiscrazy'
    ]
}

# Configurar sua região
REGIAO = 'newyork'  # ⚠️ MUDE AQUI!

# ====================
# 🔍 FUNÇÕES DE BUSCA
# ====================

def buscar_reddit(filtros=None, limite=50):
    """
    Busca anúncios no Reddit
    
    Args:
        filtros: dict com preco_max, tipos, etc
        limite: máximo de posts por subreddit
    
    Returns:
        Lista de anúncios
    """
    
    if filtros is None:
        filtros = {'preco_max': 1500, 'tipos': ['quarto', 'apartamento', 'studio']}
    
    print(f"\n🔴 Buscando no Reddit...")
    
    # Verificar credenciais
    if REDDIT_CLIENT_ID == "seu_client_id_aqui":
        print("  ⚠️  Configure as credenciais do Reddit primeiro!")
        print("  📝 Veja instruções em: https://www.reddit.com/prefs/apps")
        return []
    
    try:
        # Inicializar Reddit API
        reddit = praw.Reddit(
            client_id=REDDIT_CLIENT_ID,
            client_secret=REDDIT_CLIENT_SECRET,
            user_agent=REDDIT_USER_AGENT
        )
        
        # Pegar subreddits relevantes
        subreddits_lista = SUBREDDITS.get(REGIAO, []) + SUBREDDITS.get('geral', [])
        
        print(f"  📱 Buscando em {len(subreddits_lista)} subreddits...")
        
        todos_resultados = []
        
        for subreddit_name in subreddits_lista:
            try:
                resultados = buscar_subreddit(reddit, subreddit_name, filtros, limite)
                todos_resultados.extend(resultados)
            except Exception as e:
                print(f"  ⚠️  Erro no r/{subreddit_name}: {e}")
                continue
        
        print(f"  ✅ {len(todos_resultados)} anúncios encontrados")
        return todos_resultados
    
    except Exception as e:
        print(f"  ❌ Erro ao conectar com Reddit: {e}")
        return []

def buscar_subreddit(reddit, subreddit_name, filtros, limite):
    """
    Busca anúncios em um subreddit específico
    """
    resultados = []
    
    try:
        subreddit = reddit.subreddit(subreddit_name)
        
        # Palavras-chave para buscar
        keywords = [
            'rent available',
            'room available', 
            'apartment available',
            'looking for roommate',
            'sublet',
            'lease',
            'move in'
        ]
        
        posts_processados = set()
        
        # Buscar por cada keyword
        for keyword in keywords[:2]:  # Limitar a 2 keywords para não demorar
            for post in subreddit.search(keyword, time_filter='week', limit=limite//2):
                
                # Evitar processar o mesmo post múltiplas vezes
                if post.id in posts_processados:
                    continue
                
                posts_processados.add(post.id)
                
                # Verificar se é anúncio de aluguel
                if eh_anuncio_aluguel_reddit(post):
                    anuncio = extrair_dados_reddit(post, subreddit_name)
                    
                    if anuncio and passar_filtros_reddit(anuncio, filtros):
                        resultados.append(anuncio)
        
        # Também checar posts novos (hot)
        for post in subreddit.hot(limit=20):
            if post.id not in posts_processados:
                if eh_anuncio_aluguel_reddit(post):
                    anuncio = extrair_dados_reddit(post, subreddit_name)
                    if anuncio and passar_filtros_reddit(anuncio, filtros):
                        resultados.append(anuncio)
        
        if resultados:
            print(f"    ✅ r/{subreddit_name}: {len(resultados)} anúncios")
    
    except Exception as e:
        pass
    
    return resultados

def eh_anuncio_aluguel_reddit(post):
    """
    Verifica se post é anúncio de aluguel
    """
    # Título + corpo do post
    texto = (post.title + ' ' + post.selftext).lower()
    
    # Palavras-chave positivas
    palavras_aluguel = [
        'rent', 'available', 'lease', 'sublet', 'roommate',
        'bedroom', 'apartment', 'room', 'studio', 'move in'
    ]
    
    # Deve ter pelo menos 2 palavras relacionadas
    count = sum(1 for palavra in palavras_aluguel if palavra in texto)
    
    if count < 2:
        return False
    
    # Filtrar posts de quem PROCURA (não oferece)
    palavras_procura = [
        'looking for', 'searching for', 'need a', 'seeking',
        'anyone know', 'recommendations', 'help find'
    ]
    
    # Se tem palavra de procura no início do título, provavelmente é procura
    titulo_inicio = post.title[:50].lower()
    if any(palavra in titulo_inicio for palavra in palavras_procura):
        return False
    
    return True

def extrair_dados_reddit(post, subreddit_name):
    """
    Extrai dados estruturados de um post do Reddit
    """
    try:
        titulo = post.title
        corpo = post.selftext
        texto_completo = f"{titulo} {corpo}"
        
        # Extrair preço
        preco = extrair_preco_reddit(texto_completo)
        
        # Extrair tipo
        tipo = extrair_tipo_reddit(texto_completo)
        
        # Extrair bairro/localização
        bairro = extrair_bairro_reddit(texto_completo)
        
        # Extrair contato
        contato = extrair_contato_reddit(texto_completo)
        
        # Data
        data_timestamp = datetime.fromtimestamp(post.created_utc)
        
        return {
            'fonte': 'Reddit',
            'subreddit': f"r/{subreddit_name}",
            'titulo': titulo,
            'preco': preco,
            'bairro': bairro,
            'tipo': tipo,
            'contato': contato,
            'link': f"https://reddit.com{post.permalink}",
            'data': data_timestamp.isoformat(),
            'descricao': corpo[:300] if corpo else titulo,
            'tem_foto': len(post.preview.get('images', [])) > 0 if hasattr(post, 'preview') else False,
            'autor': str(post.author),
            'upvotes': post.score,
            'comentarios': post.num_comments
        }
    
    except Exception as e:
        return None

def extrair_preco_reddit(texto):
    """Extrai preço do texto"""
    patterns = [
        r'\$\s?(\d+(?:,\d{3})*)',
        r'(\d+(?:,\d{3})*)\s?(?:/month|per month|monthly|/mo)',
        r'rent[:\s]+\$?(\d+(?:,\d{3})*)',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, texto, re.IGNORECASE)
        if match:
            preco_str = match.group(1).replace(',', '')
            try:
                preco = int(preco_str)
                if 200 <= preco <= 5000:  # Validar range razoável
                    return preco
            except:
                continue
    
    return None

def extrair_tipo_reddit(texto):
    """Extrai tipo de imóvel"""
    texto_lower = texto.lower()
    
    if 'studio' in texto_lower:
        return 'studio'
    
    if 'bedroom' in texto_lower or 'room' in texto_lower:
        # Verificar se tem número de quartos
        br_match = re.search(r'(\d+)\s*(?:br|bedroom)', texto_lower)
        if br_match:
            num = int(br_match.group(1))
            if num == 1:
                return 'quarto'
            else:
                return 'apartamento'
        
        # Se só diz "room", provavelmente é quarto compartilhado
        if 'share' in texto_lower or 'roommate' in texto_lower:
            return 'quarto'
    
    if 'apartment' in texto_lower or 'apt' in texto_lower:
        return 'apartamento'
    
    if 'house' in texto_lower:
        return 'casa'
    
    return None

def extrair_bairro_reddit(texto):
    """Extrai bairro/região"""
    # Bairros comuns (ajuste para sua cidade)
    bairros_conhecidos = [
        'Queens', 'Brooklyn', 'Bronx', 'Manhattan', 'Staten Island',
        'Astoria', 'Flushing', 'Jackson Heights', 'Williamsburg',
        'Park Slope', 'Bushwick', 'Corona', 'Long Island City',
        'Harlem', 'Upper East Side', 'Upper West Side', 'Midtown',
        'East Village', 'West Village', 'Chelsea', 'SoHo', 'Tribeca'
    ]
    
    for bairro in bairros_conhecidos:
        if bairro.lower() in texto.lower():
            return bairro
    
    # Procurar padrões como "in X", "located in X"
    patterns = [
        r'(?:in|at|located in|near)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, texto)
        if match:
            return match.group(1)
    
    return None

def extrair_contato_reddit(texto):
    """Extrai informação de contato"""
    # Email
    email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', texto)
    if email_match:
        return email_match.group()
    
    # Telefone
    tel_patterns = [
        r'\+?\d{1,3}[-.\s]?\(?\d{2,3}\)?[-.\s]?\d{3,4}[-.\s]?\d{4}',
        r'\(\d{3}\)\s?\d{3}[-.]?\d{4}',
    ]
    
    for pattern in tel_patterns:
        match = re.search(pattern, texto)
        if match:
            return match.group()
    
    # Reddit username
    return None  # Username já está no campo 'autor'

def passar_filtros_reddit(anuncio, filtros):
    """Verifica se anúncio passa pelos filtros"""
    
    # Filtro de preço
    if anuncio['preco']:
        if anuncio['preco'] > filtros['preco_max']:
            return False
    
    # Filtro de tipo
    if filtros.get('tipos') and anuncio['tipo']:
        if anuncio['tipo'] not in filtros['tipos']:
            return False
    
    # Filtro de bairro
    if filtros.get('bairros') and anuncio['bairro']:
        bairros_filtro = [b.lower() for b in filtros['bairros']]
        if not any(b in anuncio['bairro'].lower() for b in bairros_filtro):
            return False
    
    return True

# ====================
# 🔧 FUNÇÃO WRAPPER
# ====================

async def buscar_reddit_wrapper(filtros):
    """
    Função assíncrona para ser chamada pelo bot principal
    """
    return buscar_reddit(filtros, limite=30)

# ====================
# 🧪 TESTE
# ====================

if __name__ == '__main__':
    print("🧪 TESTANDO BUSCA NO REDDIT\n")
    
    # Verificar credenciais
    if REDDIT_CLIENT_ID == "seu_client_id_aqui":
        print("❌ ERRO: Configure as credenciais do Reddit primeiro!\n")
        print("📝 COMO OBTER CREDENCIAIS:")
        print("1. Acesse: https://www.reddit.com/prefs/apps")
        print("2. Clique em 'create another app...'")
        print("3. Preencha:")
        print("   - name: RentBot")
        print("   - type: script")
        print("   - redirect uri: http://localhost:8080")
        print("4. Clique em 'create app'")
        print("5. Copie:")
        print("   - client_id (abaixo do nome do app)")
        print("   - client_secret (campo 'secret')")
        print("6. Cole no arquivo busca_reddit.py\n")
    else:
        # Testar busca
        filtros_teste = {
            'preco_max': 1200,
            'tipos': ['quarto', 'studio', 'apartamento'],
            'bairros': []
        }
        
        resultados = buscar_reddit(filtros_teste, limite=20)
        
        # Mostrar resultados
        print(f"\n📊 RESULTADOS: {len(resultados)} anúncios\n")
        print("="*70)
        
        for i, anuncio in enumerate(resultados[:5], 1):
            print(f"\n{i}. {anuncio['titulo']}")
            print(f"   🔴 {anuncio['subreddit']}")
            
            if anuncio['preco']:
                print(f"   💰 ${anuncio['preco']}/mês")
            
            if anuncio['bairro']:
                print(f"   📍 {anuncio['bairro']}")
            
            if anuncio['tipo']:
                print(f"   🏠 Tipo: {anuncio['tipo'].title()}")
            
            print(f"   👤 Por: u/{anuncio['autor']}")
            print(f"   ⬆️  {anuncio['upvotes']} upvotes | 💬 {anuncio['comentarios']} comentários")
            print(f"   🔗 {anuncio['link']}")
            print("   " + "-"*66)
        
        print("\n" + "="*70)
        print("✅ Teste concluído!")
        print("\n💡 Para usar no bot:")
        print("   from busca_reddit import buscar_reddit_wrapper")
        print("   resultados = await buscar_reddit_wrapper(filtros)")
