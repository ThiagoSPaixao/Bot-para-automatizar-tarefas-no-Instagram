"""
Configurações do Bot GanharNasRedes
"""
import os
from dotenv import load_dotenv

# Carrega variáveis de ambiente
load_dotenv()

# Configurações principais
CONFIG = {
    # Site alvo
    'site_url': 'https://www.ganharnasredes.com',
    
    # Credenciais (usar .env em produção)
    'site_username': os.getenv('SITE_USERNAME', 'seu_usuario'),
    'site_password': os.getenv('SITE_PASSWORD', 'sua_senha'),
    'instagram_username': os.getenv('INSTAGRAM_USERNAME', ''),
    'instagram_password': os.getenv('INSTAGRAM_PASSWORD', ''),
    
    # Limites de segurança
    'max_tasks_per_session': 30,      # Tarefas por sessão
    'max_tasks_per_hour': 50,          # Limite por hora
    'max_tasks_per_day': 200,          # Limite diário
    
    # Delays (em segundos)
    'delay_between_tasks': (5, 15),    # Min, max entre tarefas
    'delay_after_cycle': (60, 120),    # Após cada ciclo
    'delay_random_click': (1, 3),      # Entre cliques
    'delay_human_typing': (0.1, 0.3),  # Digitação humana
    
    # Comportamento
    'headless_mode': False,             # Rodar sem interface
    'save_screenshots': True,           # Salvar screenshots
    'use_instagrapi': True,             # Usar API do Instagram
    'two_factor_auth': False,           # Autenticação 2 fatores
    
    # Caminhos
    'cookies_file': 'session/cookies.pkl',
    'instagram_session_file': 'session/instagram_session.json',
    'log_file': 'logs/bot.log',
    
    # User agents rotativos
    'user_agents': [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    ]
}