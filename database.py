"""
💾 GERENCIAMENTO DE USUÁRIOS
Estrutura plana - sem subpastas
"""

import json
from datetime import datetime
from pathlib import Path
import config

class UserDatabase:
    def __init__(self):
        self.file_path = Path("data/users_data.json")
        self.file_path.parent.mkdir(exist_ok=True)
        self.data = self._load()
    
    def _load(self):
        """Carrega dados"""
        if self.file_path.exists():
            with open(self.file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def _save(self):
        """Salva dados"""
        with open(self.file_path, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False)
    
    def get_or_create_user(self, user_id, name="User"):
        """Pega ou cria usuário"""
        user_id_str = str(user_id)
        
        if user_id_str not in self.data:
            self.data[user_id_str] = {
                'name': name,
                'filtros': {
                    'preco_max': config.PRECO_MAX_PADRAO,
                    'tipos': ['quarto', 'apartamento', 'studio'],
                    'bairros': []
                },
                'favoritos': [],
                'data_cadastro': datetime.now().isoformat(),
                'total_buscas': 0
            }
            self._save()
        
        return self.data[user_id_str]
    
    def get_user(self, user_id):
        """Pega usuário"""
        return self.get_or_create_user(user_id)
    
    def update_user(self, user_id, data):
        """Atualiza usuário"""
        user_id_str = str(user_id)
        self.data[user_id_str] = data
        self._save()
    
    def save_search_results(self, user_id, resultados):
        """Salva resultados"""
        user = self.get_user(user_id)
        user['ultima_busca'] = {
            'data': datetime.now().isoformat(),
            'total': len(resultados),
            'resultados': resultados
        }
        user['total_buscas'] = user.get('total_buscas', 0) + 1
        self.update_user(user_id, user)
    
    def get_search_results(self, user_id):
        """Pega resultados"""
        user = self.get_user(user_id)
        ultima = user.get('ultima_busca', {})
        return ultima.get('resultados', [])
    
    def get_admin_stats(self):
        """Stats para admin"""
        return {
            'total_users': len(self.data),
            'total_vip': len(config.USUARIOS_VIP),
            'buscas_total': sum(u.get('total_buscas', 0) for u in self.data.values()),
            'receita_mensal': len(config.USUARIOS_VIP) * config.PRECO_MENSAL,
        }
