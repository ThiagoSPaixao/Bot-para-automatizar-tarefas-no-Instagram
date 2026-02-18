"""
Gerenciamento do navegador Chrome com anti-detecção
"""
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import random
from utils import logger, load_cookies, save_cookies

class BrowserManager:
    """Gerencia a instância do Chrome"""
    
    def __init__(self, config):
        self.config = config
        self.driver = None
        self.wait = None
        
    def setup_driver(self):
        """Configura o Chrome com opções anti-detecção"""
        options = webdriver.ChromeOptions()
        
        # Anti-detecção
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        # User agent aleatório
        user_agent = random.choice(self.config['user_agents'])
        options.add_argument(f'user-agent={user_agent}')
        
        # Performance
        options.add_argument('--disable-gpu')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        
        # Idioma
        options.add_argument('--lang=pt-BR')
        
        # Headless mode
        if self.config['headless_mode']:
            options.add_argument('--headless')
        
        # Inicializa driver
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=options)
        
        # Remove flag de automação
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        # Configura wait padrão
        self.wait = WebDriverWait(self.driver, 10)
        
        logger.info("✅ Navegador configurado com sucesso")
        return self.driver
    
    def load_session(self):
        """Tenta carregar sessão anterior"""
        try:
            self.driver.get(self.config['site_url'])
            if load_cookies(self.driver, self.config['cookies_file']):
                self.driver.refresh()
                logger.info("✅ Sessão carregada com sucesso")
                return True
        except Exception as e:
            logger.error(f"Erro ao carregar sessão: {e}")
        return False
    
    def save_session(self):
        """Salva sessão atual"""
        save_cookies(self.driver, self.config['cookies_file'])
        
    def close(self):
        """Encerra o navegador"""
        if self.driver:
            self.save_session()
            self.driver.quit()
            logger.info("🛑 Navegador encerrado")