"""
Execução de ações no Instagram via Selenium ou API
"""
import time
import random
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from instagrapi import Client
from utils import logger, intelligent_delay, human_typing
import os
import json

class InstagramActions:
    """Gerenciamento de ações no Instagram"""
    
    def __init__(self, config, browser_manager):
        self.config = config
        self.browser = browser_manager
        self.driver = browser_manager.driver
        self.api_client = None
        
        if config['use_instagrapi']:
            self.setup_instagrapi()
    
    def setup_instagrapi(self):
        """Configura cliente Instagrapi"""
        try:
            self.api_client = Client()
            
            # Tenta carregar sessão
            session_file = self.config['instagram_session_file']
            if os.path.exists(session_file):
                self.api_client.load_settings(session_file)
                logger.info("✅ Sessão Instagrapi carregada")
            else:
                # Login
                self.api_client.login(
                    self.config['instagram_username'],
                    self.config['instagram_password']
                )
                # Salva sessão
                self.api_client.dump_settings(session_file)
                logger.info("✅ Login Instagrapi realizado")
                
        except Exception as e:
            logger.error(f"❌ Erro no Instagrapi: {e}")
            self.api_client = None
    
    def execute_via_selenium(self, task):
        """Executa ação via Selenium"""
        try:
            # Abre nova aba
            self.driver.execute_script("window.open('');")
            self.driver.switch_to.window(self.driver.window_handles[-1])
            
            # Navega para o alvo
            target_url = task.get('url', f"https://instagram.com/{task['username']}")
            self.driver.get(target_url)
            
            intelligent_delay(3)
            
            # Executa ação específica
            if task['action'] == 'follow':
                result = self.follow_user_selenium()
            elif task['action'] == 'like':
                result = self.like_post_selenium(task.get('post_url'))
            else:
                result = False
            
            # Fecha aba
            self.driver.close()
            self.driver.switch_to.window(self.driver.window_handles[0])
            
            return result
            
        except Exception as e:
            logger.error(f"Erro na execução Selenium: {e}")
            return False
    
    def execute_via_api(self, task):
        """Executa ação via Instagrapi"""
        if not self.api_client:
            logger.warning("⚠️ API não disponível, usando Selenium")
            return self.execute_via_selenium(task)
        
        try:
            if task['action'] == 'follow':
                user_id = self.api_client.user_id_from_username(task['username'])
                self.api_client.user_follow(user_id)
                logger.info(f"✅ Seguiu @{task['username']} via API")
                
            elif task['action'] == 'like':
                media_id = self.api_client.media_pk_from_url(task['post_url'])
                self.api_client.media_like(media_id)
                logger.info(f"✅ Curtiu post via API")
            
            return True
            
        except Exception as e:
            logger.error(f"Erro na API: {e}")
            return False
    
    def follow_user_selenium(self):
        """Segue usuário via Selenium"""
        try:
            # Procura botão seguir
            follow_buttons = self.driver.find_elements(
                By.XPATH, 
                "//button[contains(text(), 'Seguir') or contains(text(), 'Follow')]"
            )
            
            if follow_buttons:
                # Verifica se já segue
                if "Seguindo" not in follow_buttons[0].text:
                    follow_buttons[0].click()
                    intelligent_delay(2)
                    logger.info(f"✅ Seguiu usuário")
                    return True
                else:
                    logger.info("ℹ️ Já segue este usuário")
                    return True  # Considera como sucesso
                    
        except Exception as e:
            logger.error(f"Erro ao seguir: {e}")
        return False
    
    def like_post_selenium(self, post_url):
        """Curti post via Selenium"""
        try:
            # Procura botão curtir
            like_buttons = self.driver.find_elements(
                By.XPATH,
                "//svg[@aria-label='Curtir' or @aria-label='Like']/.."
            )
            
            if like_buttons:
                # Verifica se já curtiu
                if "Descurtir" not in self.driver.page_source:
                    like_buttons[0].click()
                    intelligent_delay(2)
                    logger.info(f"✅ Curtiu post")
                    return True
                else:
                    logger.info("ℹ️ Já curtiu este post")
                    return True
                    
        except Exception as e:
            logger.error(f"Erro ao curtir: {e}")
        return False
    
    def execute_action(self, task):
        """Executa ação conforme configuração"""
        if self.config['use_instagrapi'] and self.api_client:
            return self.execute_via_api(task)
        else:
            return self.execute_via_selenium(task)