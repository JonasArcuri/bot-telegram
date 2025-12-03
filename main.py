import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ChatJoinRequestHandler, ConversationHandler, MessageHandler, filters
from flask import Flask, request, jsonify
import config
from bot_handlers import (
    start_command, chat_join_request, button_callback, copy_pix_callback,
    ASKING_CPF, handle_cpf_input, cancel, status_command, minha_conta_command, ajuda_command
)
from webhook_handler import handle_asaas_webhook, set_bot_instance as set_webhook_bot, verify_asaas_webhook
from cron_jobs import setup_cron_jobs, set_bot_instance as set_cron_bot
from payment_checker import setup_payment_checker, set_bot_instance as set_payment_bot
from apscheduler.schedulers.asyncio import AsyncIOScheduler

# Configurar logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Criar aplicação do Telegram
application = Application.builder().token(config.TELEGRAM_BOT_TOKEN).build()

# Registrar handlers
application.add_handler(CommandHandler("start", start_command))
application.add_handler(CommandHandler("status", status_command))
application.add_handler(CommandHandler("assinatura", status_command))  # Alias
application.add_handler(CommandHandler("minhaconta", minha_conta_command))
application.add_handler(CommandHandler("info", minha_conta_command))  # Alias
application.add_handler(CommandHandler("ajuda", ajuda_command))
application.add_handler(CommandHandler("help", ajuda_command))  # Alias

# Handler de conversa para CPF/CNPJ
cpf_conversation = ConversationHandler(
    entry_points=[CallbackQueryHandler(button_callback, pattern="^pix_(monthly|yearly)$")],
    states={
        ASKING_CPF: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_cpf_input)],
    },
    fallbacks=[CommandHandler("cancel", cancel)],
)
application.add_handler(cpf_conversation)
application.add_handler(CallbackQueryHandler(button_callback, pattern="^(plan_monthly|plan_yearly|pix_|checkout_)"))
application.add_handler(CallbackQueryHandler(copy_pix_callback, pattern="^copy_pix_"))
application.add_handler(ChatJoinRequestHandler(chat_join_request))

# Configurar CRON jobs
scheduler = AsyncIOScheduler()
setup_cron_jobs(scheduler)
setup_payment_checker(scheduler)  # Verificador de pagamentos Pix

# Flask app para webhooks
flask_app = Flask(__name__)

@flask_app.route("/webhook/asaas", methods=["POST"])
def asaas_webhook():
    """Endpoint para webhooks do Asaas"""
    payload = request.get_json()
    token = request.headers.get("asaas-access-token") or request.headers.get("token", "")
    
    try:
        # Verificar token do webhook
        if not verify_asaas_webhook(str(payload), token):
            logger.warning("Webhook do Asaas com token inválido")
            return jsonify({"error": "Token inválido"}), 401
        
        result = handle_asaas_webhook(payload)
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Erro no webhook do Asaas: {e}")
        return jsonify({"error": str(e)}), 400

@flask_app.route("/success", methods=["GET"])
def checkout_success():
    """Página de sucesso do checkout"""
    return "<h1>Pagamento realizado com sucesso!</h1><p>Você receberá uma mensagem no Telegram em breve.</p>", 200

@flask_app.route("/cancel", methods=["GET"])
def checkout_cancel():
    """Página de cancelamento do checkout"""
    return "<h1>Checkout cancelado</h1><p>Nenhum pagamento foi processado.</p>", 200

@flask_app.route("/health", methods=["GET"])
def health_check():
    """Health check"""
    return jsonify({"status": "ok"}), 200

async def post_init(app: Application):
    """Inicialização pós-startup"""
    # Validar configurações
    config.validate_config()
    
    # Inicializar banco de dados
    from database import init_database
    try:
        init_database()
    except ConnectionError as e:
        logger.error(f"❌ Erro de conexão com banco de dados: {e}")
        logger.error("💡 Soluções:")
        logger.error("   1. Reative o banco no Supabase: https://supabase.com/dashboard")
        logger.error("   2. OU use SQLite temporariamente: altere DATABASE_URL=sqlite:///bot.db no .env")
        logger.error("   3. Execute: python test_db_connection.py para testar")
        raise
    except Exception as e:
        logger.error(f"❌ Erro ao inicializar banco de dados: {e}")
        logger.error("💡 Execute: python test_db_connection.py para diagnosticar")
        raise
    
    # Definir instância do bot para webhooks, cron jobs e verificação de pagamentos
    set_webhook_bot(app.bot)
    set_cron_bot(app.bot)
    set_payment_bot(app.bot)
    
    # Iniciar scheduler
    scheduler.start()
    logger.info("Scheduler iniciado")

async def post_shutdown(app: Application):
    """Limpeza no shutdown"""
    try:
        if scheduler.running:
            scheduler.shutdown()
            logger.info("Scheduler encerrado")
    except Exception as e:
        # Ignorar erros no shutdown se o scheduler não foi inicializado corretamente
        logger.debug(f"Erro ao encerrar scheduler (pode ser ignorado): {e}")

def run_bot():
    """Executa o bot"""
    # Configurar callbacks
    application.post_init = post_init
    application.post_shutdown = post_shutdown
    
    # Iniciar bot
    # Para desenvolvimento, sempre usar polling
    # Webhook só deve ser usado em produção com configuração adequada
    # O webhook do Telegram requer secret_token e configuração no Telegram
    logger.info("Iniciando bot em modo polling (desenvolvimento)...")
    logger.info("💡 Para usar webhook em produção, configure secret_token e webhook no Telegram")
    application.run_polling(
        allowed_updates=Update.ALL_TYPES,
        drop_pending_updates=True
    )

if __name__ == "__main__":
    # Executar Flask em thread separada
    import threading
    
    flask_thread = threading.Thread(
        target=lambda: flask_app.run(host="0.0.0.0", port=5000, debug=False),
        daemon=True
    )
    flask_thread.start()
    
    # Executar bot
    run_bot()

