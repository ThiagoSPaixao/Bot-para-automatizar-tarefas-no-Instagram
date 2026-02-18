"""
Bot principal para GanharNasRedes.com
"""
import sys
import time
import signal
from datetime import datetime
from config import CONFIG
from browser_manager import BrowserManager
from instagram_actions import InstagramActions
from ganharnasredes_parser import GanharNasRedesParser
from utils import logger, BotStats, RateLimiter, intelligent_delay

class GanharNasRedesBot:
    """Classe principal do bot"""
    
    def __init__(self, config):
        self.config = config
        self.stats = BotStats()
        self.rate_limiter = RateLimiter(
            max_per_hour=config['max_tasks_per_hour'],
            max_per_day=config['max_tasks_per_day']
        )
        self.running = True
        
        # Configura signal handlers
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
        
        # Inicializa componentes
        self.browser = BrowserManager(config)
        self.driver = self.browser.setup_driver()
        self.parser = GanharNasRedesParser(self.browser)
        self.instagram = InstagramActions(config, self.browser)
        
    def signal_handler(self, signum, frame):
        """Trata sinais de interrupção"""
        logger.info("🛑 Recebido sinal de interrupção. Encerrando...")
        self.running = False
        
    def login_site(self):
        """Login no ganharnasredes.com"""
        logger.info("🔑 Fazendo login no site...")
        
        if self.parser.login(self.config['site_username'], self.config['site_password']):
            logger.info("✅ Login realizado com sucesso!")
            return True
        else:
            logger.error("❌ Falha no login")
            return False
    
    def process_task(self, task):
        """Processa uma tarefa individual"""
        logger.info(f"📌 Processando: {task['action']} @{task['username']}")
        
        # Executa ação no Instagram
        if self.instagram.execute_action(task):
            intelligent_delay(2)
            
            # Confirma no site
            if self.parser.confirm_task(task):
                self.stats.tasks_done += 1
                self.stats.points_earned += task.get('points', 10)  # Valor padrão
                self.rate_limiter.increment()
                
                logger.info(f"✅ Tarefa concluída! Total: {self.stats.tasks_done}")
                return True
        
        logger.warning(f"⚠️ Falha na tarefa")
        self.stats.errors += 1
        return False
    
    def run(self):
        """Loop principal do bot"""
        logger.info("🚀 Iniciando bot GanharNasRedes...")
        
        # Login no site
        if not self.login_site():
            logger.error("Não foi possível fazer login. Encerrando.")
            return
        
        # Loop principal
        while self.running and self.stats.tasks_done < self.config['max_tasks_per_session']:
            try:
                # Verifica limites
                if not self.rate_limiter.check_limits():
                    logger.info("🏁 Limite diário atingido. Encerrando.")
                    break
                
                # Busca tarefas
                tasks = self.parser.get_available_tasks()
                
                if not tasks:
                    logger.info("⏳ Sem tarefas disponíveis. Aguardando...")
                    intelligent_delay(60, human_like=False)
                    continue
                
                # Processa tarefas
                for task in tasks:
                    if not self.running:
                        break
                    
                    self.process_task(task)
                    
                    # Mostra status
                    self.stats.show_status()
                    
                    # Delay entre tarefas
                    delay = intelligent_delay(
                        random.uniform(*self.config['delay_between_tasks']),
                        human_like=True
                    )
                
                # Delay após ciclo completo
                logger.info("🔄 Ciclo completo. Aguardando...")
                intelligent_delay(
                    random.uniform(*self.config['delay_after_cycle']),
                    human_like=False
                )
                
            except Exception as e:
                logger.error(f"Erro no loop principal: {e}")
                self.stats.errors += 1
                
                # Em caso de erro grave, aguarda mais
                intelligent_delay(120, human_like=False)
        
        # Finalização
        self.finish()
    
    def finish(self):
        """Finaliza o bot"""
        logger.info("📊 Estatísticas finais:")
        self.stats.show_status()
        
        if self.stats.errors > 0:
            logger.warning(f"⚠️ Ocorreram {self.stats.errors} erros durante a execução")
        
        self.browser.close()
        logger.info("👋 Bot encerrado")

def main():
    """Função principal"""
    try:
        bot = GanharNasRedesBot(CONFIG)
        bot.run()
    except KeyboardInterrupt:
        logger.info("👋 Bot interrompido pelo usuário")
    except Exception as e:
        logger.error(f"❌ Erro fatal: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()