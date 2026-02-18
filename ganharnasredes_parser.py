"""
Parser para extrair tarefas do site GanharNasRedes
"""
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from utils import logger, intelligent_delay
import time
import re

class GanharNasRedesParser:
    """Parser específico para o site"""
    
    def __init__(self, browser_manager):
        self.browser = browser_manager
        self.driver = browser_manager.driver
        self.wait = browser_manager.wait
    
    def login(self, username, password):
        """Realiza login no site"""
        try:
            self.driver.get(self.browser.config['site_url'])
            
            # Tenta carregar sessão primeiro
            if self.browser.load_session():
                if self.check_logged_in():
                    return True
            
            # Login manual
            login_btn = self.find_element_robust(['Entrar', 'Login', 'Sign in'])
            if login_btn:
                login_btn.click()
                intelligent_delay(2)
            
            # Preenche credenciais
            username_field = self.find_element_robust(['username', 'email', 'usuário'], by_type='input')
            password_field = self.find_element_robust(['password', 'senha'], by_type='input')
            
            if username_field and password_field:
                username_field.clear()
                username_field.send_keys(username)
                intelligent_delay(1)
                
                password_field.clear()
                password_field.send_keys(password)
                intelligent_delay(1)
                
                # Botão de submit
                submit_btn = self.find_element_robust(['Entrar', 'Login', 'Submit', 'Acessar'])
                if submit_btn:
                    submit_btn.click()
                    intelligent_delay(5)
                    
                    # Salva sessão
                    self.browser.save_session()
                    
                    return self.check_logged_in()
            
            return False
            
        except Exception as e:
            logger.error(f"Erro no login: {e}")
            return False
    
    def check_logged_in(self):
        """Verifica se está logado"""
        try:
            # Procura elementos que indicam login
            indicators = ['minha conta', 'perfil', 'sair', 'logout', 'pontos']
            page_text = self.driver.page_source.lower()
            
            for indicator in indicators:
                if indicator in page_text:
                    return True
                    
            return False
        except:
            return False
    
    def find_element_robust(self, texts, by_type='button', timeout=5):
        """
        Encontra elemento por múltiplos textos possíveis
        
        Args:
            texts: Lista de textos a procurar
            by_type: Tipo de elemento (button, input, etc)
            timeout: Tempo máximo de espera
        """
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            for text in texts:
                try:
                    # Tenta por texto exato
                    xpath = f"//{by_type}[contains(text(), '{text}')]"
                    element = self.driver.find_element(By.XPATH, xpath)
                    if element.is_displayed():
                        return element
                except:
                    pass
                    
                try:
                    # Tenta por atributos
                    xpath = f"//{by_type}[contains(@placeholder, '{text}') or contains(@name, '{text}') or contains(@id, '{text}')]"
                    element = self.driver.find_element(By.XPATH, xpath)
                    if element.is_displayed():
                        return element
                except:
                    pass
            
            time.sleep(0.5)
        
        return None
    
    def get_available_tasks(self):
        """Extrai tarefas disponíveis da página"""
        tasks = []
        
        try:
            # Procura por cards de tarefas
            task_cards = self.driver.find_elements(
                By.XPATH,
                "//div[contains(@class, 'task') or contains(@class, 'card') or contains(@class, 'job')]"
            )
            
            for card in task_cards:
                task = self.parse_task_card(card)
                if task:
                    tasks.append(task)
            
            logger.info(f"📋 Encontradas {len(tasks)} tarefas disponíveis")
            
        except Exception as e:
            logger.error(f"Erro ao buscar tarefas: {e}")
        
        return tasks
    
    def parse_task_card(self, card):
        """Analisa um card de tarefa individual"""
        try:
            card_html = card.get_attribute('outerHTML').lower()
            task = {'action': None, 'username': None, 'url': None}
            
            # Determina tipo de ação
            if 'seguir' in card_html or 'follow' in card_html:
                task['action'] = 'follow'
            elif 'curtir' in card_html or 'like' in card_html:
                task['action'] = 'like'
            else:
                return None
            
            # Extrai username (padrão @usuario)
            username_match = re.search(r'@(\w+)', card_html)
            if username_match:
                task['username'] = username_match.group(1)
            
            # Extrai URL
            url_elements = card.find_elements(By.XPATH, ".//a[@href]")
            for elem in url_elements:
                href = elem.get_attribute('href')
                if 'instagram.com' in href:
                    task['url'] = href
                    if not task['username']:
                        # Tenta extrair username da URL
                        user_match = re.search(r'instagram\.com/([^/?]+)', href)
                        if user_match:
                            task['username'] = user_match.group(1)
                    break
            
            # Botão de verificar/concluir
            confirm_btn = card.find_elements(
                By.XPATH,
                ".//button[contains(text(), 'Verificar') or contains(text(), 'Concluir') or contains(text(), 'Confirmar')]"
            )
            if confirm_btn:
                task['confirm_button'] = confirm_btn[0]
            
            return task if task['username'] else None
            
        except Exception as e:
            logger.debug(f"Erro ao parsear card: {e}")
            return None
    
    def confirm_task(self, task):
        """Confirma conclusão da tarefa no site"""
        try:
            if 'confirm_button' in task:
                task['confirm_button'].click()
                intelligent_delay(3)
                logger.info(f"✅ Tarefa confirmada")
                return True
            else:
                # Procura botão de confirmar na página
                confirm_btn = self.find_element_robust(['Verificar', 'Concluir', 'Confirmar'])
                if confirm_btn:
                    confirm_btn.click()
                    intelligent_delay(3)
                    logger.info(f"✅ Tarefa confirmada")
                    return True
                    
        except Exception as e:
            logger.error(f"Erro ao confirmar tarefa: {e}")
        
        return False