"""
Utilitários para o bot
"""
import logging
import random
import time
import json
import pickle
import os
from datetime import datetime, timedelta
from fake_useragent import UserAgent
from colorama import init, Fore, Style

# Inicializa colorama
init(autoreset=True)

# Configuração de logging
def setup_logging(log_file='logs/bot.log'):
    """Configura o sistema de logging"""
    os.makedirs('logs', exist_ok=True)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

logger = setup_logging()

class BotStats:
    """Estatísticas do bot"""
    def __init__(self):
        self.tasks_done = 0
        self.points_earned = 0
        self.start_time = datetime.now()
        self.errors = 0
        
    def get_runtime(self):
        """Retorna tempo de execução formatado"""
        runtime = datetime.now() - self.start_time
        hours = runtime.seconds // 3600
        minutes = (runtime.seconds % 3600) // 60
        seconds = runtime.seconds % 60
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    
    def show_status(self):
        """Exibe status no terminal"""
        status = f"""
{Fore.CYAN}{'='*60}
{Fore.YELLOW}🤖 Bot GanharNasRedes - Status
{Fore.GREEN}📊 Tarefas hoje: {self.tasks_done}
{Fore.GREEN}💰 Pontos ganhos: {self.points_earned}
{Fore.BLUE}⏱️  Tempo ativo: {self.get_runtime()}
{Fore.RED}❌ Erros: {self.errors}
{Fore.CYAN}{'='*60}{Style.RESET_ALL}
"""
        print(status)

def intelligent_delay(base_delay=10, human_like=True):
    """
    Delay inteligente com comportamento humano
    
    Args:
        base_delay: Tempo base em segundos
        human_like: Adicionar variação humana
    """
    if human_like:
        # Variação aleatória
        variation = random.uniform(-3, 5)
        total_delay = max(3, base_delay + variation)
        
        # Às vezes, delay mais longo (simulando distração)
        if random.random() < 0.1:  # 10% de chance
            total_delay += random.uniform(20, 40)
            logger.info(f"😴 Pausa longa de {total_delay:.1f}s...")
    else:
        total_delay = base_delay
    
    time.sleep(total_delay)
    return total_delay

def human_typing(element, text, delay_range=(0.05, 0.15)):
    """
    Digita texto simulando comportamento humano
    
    Args:
        element: Elemento Selenium
        text: Texto a ser digitado
        delay_range: Intervalo de delay entre caracteres
    """
    for char in text:
        element.send_keys(char)
        time.sleep(random.uniform(*delay_range))

def save_cookies(driver, path):
    """Salva cookies do navegador"""
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'wb') as file:
            pickle.dump(driver.get_cookies(), file)
        logger.info(f"✅ Cookies salvos em {path}")
    except Exception as e:
        logger.error(f"Erro ao salvar cookies: {e}")

def load_cookies(driver, path):
    """Carrega cookies no navegador"""
    try:
        if os.path.exists(path):
            with open(path, 'rb') as file:
                cookies = pickle.load(file)
                for cookie in cookies:
                    driver.add_cookie(cookie)
            logger.info(f"✅ Cookies carregados de {path}")
            return True
    except Exception as e:
        logger.error(f"Erro ao carregar cookies: {e}")
    return False

class RateLimiter:
    """Controlador de limites de taxa"""
    def __init__(self, max_per_hour=50, max_per_day=200):
        self.max_per_hour = max_per_hour
        self.max_per_day = max_per_day
        self.hourly_count = 0
        self.daily_count = 0
        self.hour_start = datetime.now()
        self.day_start = datetime.now()
        
    def check_limits(self):
        """Verifica se pode executar mais ações"""
        now = datetime.now()
        
        # Reset contadores
        if now - self.hour_start > timedelta(hours=1):
            self.hourly_count = 0
            self.hour_start = now
            
        if now - self.day_start > timedelta(days=1):
            self.daily_count = 0
            self.day_start = now
            
        # Verifica limites
        if self.hourly_count >= self.max_per_hour:
            wait_time = 3600 - (now - self.hour_start).seconds
            logger.warning(f"⏳ Limite por hora atingido. Aguardando {wait_time//60} minutos...")
            time.sleep(wait_time)
            self.hourly_count = 0
            self.hour_start = datetime.now()
            
        if self.daily_count >= self.max_per_day:
            logger.warning("🚫 Limite diário atingido!")
            return False
            
        return True
    
    def increment(self):
        """Incrementa contadores"""
        self.hourly_count += 1
        self.daily_count += 1