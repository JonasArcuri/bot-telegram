from apscheduler.schedulers.asyncio import AsyncIOScheduler
from datetime import datetime
from database import get_users_to_remove
import config

# Variável global para armazenar referência do bot (será definida em main.py)
bot_instance = None

def set_bot_instance(bot):
    """Define a instância do bot para cron jobs"""
    global bot_instance
    bot_instance = bot

async def remove_expired_users():
    """Remove usuários sem assinatura ativa do grupo"""
    if not bot_instance:
        print("Bot instance não disponível para remoção de usuários")
        return
    
    try:
        users_to_remove = get_users_to_remove()
        
        for user in users_to_remove:
            try:
                # Banir do grupo (remove e impede retorno até unban)
                await bot_instance.ban_chat_member(
                    chat_id=config.TELEGRAM_GROUP_ID,
                    user_id=user.telegram_id
                )
                
                # Unban imediatamente (permite retorno futuro se assinar novamente)
                await bot_instance.unban_chat_member(
                    chat_id=config.TELEGRAM_GROUP_ID,
                    user_id=user.telegram_id,
                    only_if_banned=True
                )
                
                # Notificar usuário
                try:
                    await bot_instance.send_message(
                        chat_id=user.telegram_id,
                        text=(
                            "❌ Você foi removido do grupo privado.\n\n"
                            "Sua assinatura não está mais ativa.\n\n"
                            "Use /start para assinar novamente."
                        )
                    )
                except:
                    pass  # Usuário pode ter bloqueado o bot
                
                print(f"Usuário {user.telegram_id} removido do grupo")
            except Exception as e:
                print(f"Erro ao remover usuário {user.telegram_id}: {e}")
    except Exception as e:
        print(f"Erro no cron job de remoção: {e}")

def setup_cron_jobs(scheduler: AsyncIOScheduler):
    """Configura tarefas agendadas"""
    # Executar diariamente às 3h da manhã
    scheduler.add_job(
        remove_expired_users,
        trigger="cron",
        hour=3,
        minute=0,
        id="remove_expired_users",
        replace_existing=True
    )
    print("CRON job configurado: remoção de usuários expirados (diário às 3h)")

