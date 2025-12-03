from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler, MessageHandler, filters
import config
import re
from datetime import datetime
from database import get_user_by_telegram_id, is_user_subscribed, update_user_cpf
from asaas_service import create_subscription, get_subscription_info
from pix_service import create_pix_payment, generate_qr_code
from payment_checker import add_pending_payment

# Estados da conversa
ASKING_CPF = 1

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler para o comando /start"""
    try:
        telegram_id = update.effective_user.id
        
        # Verificar se tem assinatura ativa
        if is_user_subscribed(telegram_id):
            # Usuário tem assinatura ativa - enviar link do grupo
            if config.TELEGRAM_GROUP_LINK:
                group_link = config.TELEGRAM_GROUP_LINK
            else:
                # Fallback: usar ID (precisa ser um username ou invite link)
                group_link = f"https://t.me/c/{str(config.TELEGRAM_GROUP_ID)[4:]}" if str(config.TELEGRAM_GROUP_ID).startswith("-100") else f"https://t.me/{config.TELEGRAM_GROUP_ID}"
            
            message = (
                "✅ Você tem uma assinatura ativa!\n\n"
                f"Clique no link abaixo para solicitar entrada no grupo privado:\n\n"
                f"{group_link}"
            )
            await update.message.reply_text(message)
        else:
            # Usuário não tem assinatura - enviar opções de planos
            keyboard = [
                [
                    InlineKeyboardButton("📅 Plano Mensal", callback_data="plan_monthly"),
                    InlineKeyboardButton("📆 Plano Anual", callback_data="plan_yearly"),
                ]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            message = (
                "👋 Bem-vindo!\n\n"
                "Para acessar o grupo privado, você precisa de uma assinatura ativa.\n\n"
                "Escolha um plano:"
            )
            await update.message.reply_text(message, reply_markup=reply_markup)
    except Exception as e:
        print(f"Erro no comando /start: {e}")
        try:
            await update.message.reply_text(
                "❌ Erro ao processar sua solicitação. Tente novamente mais tarde."
            )
        except:
            pass

def validate_cpf_cnpj(cpf_cnpj: str) -> bool:
    """Valida formato de CPF ou CNPJ"""
    # Remove caracteres não numéricos
    numbers = re.sub(r'[^0-9]', '', cpf_cnpj)
    
    # CPF tem 11 dígitos, CNPJ tem 14
    if len(numbers) == 11:
        return True  # CPF
    elif len(numbers) == 14:
        return True  # CNPJ
    return False

def format_cpf_cnpj(cpf_cnpj: str) -> str:
    """Formata CPF/CNPJ removendo caracteres especiais"""
    return re.sub(r'[^0-9]', '', cpf_cnpj)

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler para botões inline"""
    query = update.callback_query
    await query.answer()
    
    telegram_id = update.effective_user.id
    
    # Determinar qual plano usar
    if query.data == "plan_monthly" or query.data == "plan_yearly":
        # Salvar plan_type no contexto antes de mostrar opções
        if query.data == "plan_monthly":
            context.user_data['plan_type'] = "monthly"
            context.user_data['plan_name'] = "Mensal"
            context.user_data['value'] = config.ASAAS_PRICE_MONTHLY
        elif query.data == "plan_yearly":
            context.user_data['plan_type'] = "yearly"
            context.user_data['plan_name'] = "Anual"
            context.user_data['value'] = config.ASAAS_PRICE_YEARLY
        
        # Mostrar opções de pagamento
        await show_payment_options(update, context)
        return ConversationHandler.END
    elif query.data.startswith("pix_"):
        # Escolheu Pix - verificar se tem CPF
        plan_type = query.data.replace("pix_", "")
        
        # Validar plan_type
        if plan_type not in ["monthly", "yearly"]:
            await query.edit_message_text(
                "❌ Tipo de plano inválido. Use /start para escolher novamente."
            )
            return ConversationHandler.END
        
        plan_name = "Mensal" if plan_type == "monthly" else "Anual"
        value = config.ASAAS_PRICE_MONTHLY if plan_type == "monthly" else config.ASAAS_PRICE_YEARLY
        
        user = get_user_by_telegram_id(telegram_id)
        if not user or not user.cpf_cnpj:
            # Salvar plano escolhido no contexto
            context.user_data['plan_type'] = plan_type
            context.user_data['plan_name'] = plan_name
            context.user_data['value'] = value
            
            # Pedir CPF/CNPJ
            message = (
                f"📋 Para gerar o QR Code Pix do plano {plan_name}, preciso do seu CPF ou CNPJ.\n\n"
                "💡 Envie apenas os números (11 dígitos para CPF ou 14 para CNPJ):\n\n"
                "Exemplo: 12345678900"
            )
            await query.edit_message_text(message)
            return ASKING_CPF
        
        # Se já tem CPF, criar pagamento diretamente
        try:
            await create_pix_payment_and_send(update, context, telegram_id, plan_type, plan_name, value, user.cpf_cnpj, user.name or f"Usuário {telegram_id}")
            return ConversationHandler.END
        except ValueError as e:
            print(f"Erro de validação ao criar pagamento Pix: {e}")
            await query.edit_message_text(
                f"❌ Erro: {str(e)}\n\nUse /start para tentar novamente."
            )
            return ConversationHandler.END
        except Exception as e:
            print(f"Erro ao criar pagamento Pix: {e}")
            import traceback
            traceback.print_exc()
            await query.edit_message_text(
                "❌ Erro ao processar sua solicitação. Tente novamente mais tarde."
            )
            return ConversationHandler.END
    elif query.data.startswith("checkout_"):
        # Escolheu Checkout
        plan_type = query.data.replace("checkout_", "")
        plan_name = "Mensal" if plan_type == "monthly" else "Anual"
        value = config.ASAAS_PRICE_MONTHLY if plan_type == "monthly" else config.ASAAS_PRICE_YEARLY
        
        try:
            # Validar plan_type
            if plan_type not in ["monthly", "yearly"]:
                await query.edit_message_text(
                    "❌ Tipo de plano inválido. Use /start para escolher novamente."
                )
                return ConversationHandler.END
            
            # Criar assinatura e obter link de checkout
            subscription_data = create_subscription(telegram_id, plan_type)
            payment_link = subscription_data.get("payment_link")
            
            if not payment_link:
                await query.edit_message_text(
                    "❌ Erro ao gerar link de pagamento. Tente novamente mais tarde."
                )
                return ConversationHandler.END
            
            # Mensagem com link de checkout
            message = (
                f"💳 Checkout - Plano {plan_name}\n\n"
                f"💰 Valor: R$ {value:.2f}\n\n"
                "🔗 Clique no botão abaixo para realizar o pagamento:\n\n"
                "💡 Você pode pagar com cartão de crédito ou Pix no checkout."
            )
            
            # Botão com link de checkout
            keyboard = [[InlineKeyboardButton("💳 Ir para o Checkout", url=payment_link)]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.edit_message_text(message, reply_markup=reply_markup)
            return ConversationHandler.END
            
        except ValueError as e:
            print(f"Erro de validação ao criar checkout: {e}")
            await query.edit_message_text(
                f"❌ Erro: {str(e)}\n\nUse /start para tentar novamente."
            )
            return ConversationHandler.END
        except Exception as e:
            print(f"Erro ao criar checkout: {e}")
            import traceback
            traceback.print_exc()
            await query.edit_message_text(
                "❌ Erro ao processar sua solicitação. Tente novamente mais tarde."
            )
            return ConversationHandler.END
    else:
        await query.edit_message_text("❌ Opção inválida.")
        return ConversationHandler.END

async def handle_cpf_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler para receber CPF/CNPJ do usuário"""
    telegram_id = update.effective_user.id
    cpf_cnpj_input = update.message.text.strip()
    
    # Validar formato
    if not validate_cpf_cnpj(cpf_cnpj_input):
        await update.message.reply_text(
            "❌ CPF/CNPJ inválido!\n\n"
            "Por favor, envie apenas os números:\n"
            "• CPF: 11 dígitos (ex: 12345678900)\n"
            "• CNPJ: 14 dígitos (ex: 12345678000190)\n\n"
            "Tente novamente:"
        )
        return ASKING_CPF
    
    # Formatar CPF/CNPJ
    cpf_cnpj = format_cpf_cnpj(cpf_cnpj_input)
    
    # Obter nome do usuário
    user_name = update.effective_user.full_name or f"Usuário {telegram_id}"
    
    # Salvar no banco
    update_user_cpf(telegram_id, cpf_cnpj)
    user = get_user_by_telegram_id(telegram_id)
    if user:
        user.name = user_name
        from database import SessionLocal
        db = SessionLocal()
        try:
            db.commit()
        finally:
            db.close()
    
    # Obter dados do plano do contexto
    plan_type = context.user_data.get('plan_type')
    plan_name = context.user_data.get('plan_name')
    value = context.user_data.get('value')
    
    if not plan_type:
        await update.message.reply_text("❌ Erro: dados do plano não encontrados. Use /start novamente.")
        return ConversationHandler.END
    
    # Validar plan_type
    if plan_type not in ["monthly", "yearly"]:
        await update.message.reply_text(
            "❌ Tipo de plano inválido. Use /start para escolher novamente."
        )
        return ConversationHandler.END
    
    # Criar pagamento Pix
    try:
        await create_pix_payment_and_send(update, context, telegram_id, plan_type, plan_name, value, cpf_cnpj, user_name)
        return ConversationHandler.END
    except ValueError as e:
        print(f"Erro de validação ao criar pagamento Pix: {e}")
        await update.message.reply_text(
            f"❌ Erro: {str(e)}\n\nUse /start para tentar novamente."
        )
        return ConversationHandler.END
    except Exception as e:
        print(f"Erro ao criar pagamento Pix: {e}")
        import traceback
        traceback.print_exc()
        await update.message.reply_text(
            "❌ Erro ao processar sua solicitação. Tente novamente mais tarde."
        )
        return ConversationHandler.END

async def create_pix_payment_and_send(update, context, telegram_id: int, plan_type: str, plan_name: str, value: float, cpf_cnpj: str, name: str):
    """Cria pagamento Pix e envia QR Code"""
    # Criar pagamento Pix
    pix_data = create_pix_payment(
        telegram_id=telegram_id,
        plan_type=plan_type,
        cpf_cnpj=cpf_cnpj,
        name=name
    )
    
    payment_id = pix_data.get("payment_id")
    pix_copia_cola = pix_data.get("pix_copia_cola")
    due_date = pix_data.get("due_date")
    
    if not pix_copia_cola:
        raise Exception("Código Pix não retornado")
    
    # Gerar QR Code
    qr_code_image = generate_qr_code(pix_copia_cola)
    
    # Mensagem com instruções - Código Pix formatado para fácil cópia
    message = (
        f"💳 Pagamento Pix - Plano {plan_name}\n\n"
        f"💰 Valor: R$ {value:.2f}\n"
        f"📅 Vencimento: {due_date}\n\n"
        "📱 Escaneie o QR Code abaixo ou copie o código Pix:\n\n"
        f"<code>{pix_copia_cola}</code>\n\n"
        "💡 Toque no código acima para copiar\n\n"
        "⏳ Aguardando confirmação do pagamento..."
    )
    
    # Armazenar código Pix no contexto para uso posterior
    context.user_data[f'pix_code_{payment_id}'] = pix_copia_cola
    
    # Adicionar botão para copiar código
    keyboard = [[InlineKeyboardButton("📋 Copiar Código Pix", callback_data=f"copy_pix_{payment_id}")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    # Enviar mensagem com QR Code
    if update.callback_query:
        # Se veio de callback, enviar nova mensagem
        sent_message = await context.bot.send_photo(
            chat_id=telegram_id,
            photo=qr_code_image,
            caption=message,
            reply_markup=reply_markup,
            parse_mode="HTML"
        )
    else:
        # Se veio de mensagem de texto, responder
        sent_message = await update.message.reply_photo(
            photo=qr_code_image,
            caption=message,
            reply_markup=reply_markup,
            parse_mode="HTML"
        )
    
    # Adicionar à lista de verificação
    add_pending_payment(
        payment_id=payment_id,
        telegram_id=telegram_id,
        plan_type=plan_type,
        message_id=sent_message.message_id
    )
    
    # Editar mensagem original se veio de callback
    if update.callback_query:
        await update.callback_query.edit_message_text("✅ QR Code Pix gerado! Verifique a mensagem acima.")

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Cancela a conversa"""
    await update.message.reply_text("Operação cancelada. Use /start para começar novamente.")
    return ConversationHandler.END

async def copy_pix_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler para botão de copiar código Pix - Envia segunda mensagem apenas com o código"""
    query = update.callback_query
    await query.answer("📋 Código Pix enviado abaixo!", show_alert=False)
    
    # Extrair payment_id do callback_data
    payment_id = query.data.replace("copy_pix_", "")
    
    # Tentar buscar do contexto primeiro (mais rápido e confiável)
    pix_code = context.user_data.get(f'pix_code_{payment_id}')
    
    # Se não estiver no contexto, buscar do Asaas
    if not pix_code:
        try:
            from pix_service import get_payment_info, get_pix_qr_code
            payment_info = get_payment_info(payment_id)
            
            if payment_info:
                # Tentar diferentes campos possíveis
                pix_code = (
                    payment_info.get("pixCopiaECola") or 
                    payment_info.get("pixCopiaCola") or
                    payment_info.get("pix_copia_cola")
                )
            
            # Se ainda não encontrou, tentar buscar diretamente do endpoint de QR Code
            if not pix_code:
                pix_code = get_pix_qr_code(payment_id)
        except Exception as e:
            print(f"Erro ao buscar código Pix: {e}")
    
    if pix_code:
        # Enviar segunda mensagem APENAS com o código Pix formatado
        try:
            await query.message.reply_text(
                f"<code>{pix_code}</code>",
                parse_mode="HTML"
            )
        except Exception as e:
            # Se falhar com HTML, enviar sem formatação
            print(f"Erro ao enviar mensagem formatada: {e}")
            await query.message.reply_text(pix_code)
    else:
        # Se não encontrou o código, informar erro
        await query.answer("❌ Erro ao buscar código Pix. Tente novamente ou use o QR Code.", show_alert=True)

async def show_payment_options(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Mostra opções de pagamento (Pix ou Checkout)"""
    query = update.callback_query
    await query.answer()
    
    # Obter dados do plano do contexto
    plan_type = context.user_data.get('plan_type')
    plan_name = context.user_data.get('plan_name')
    value = context.user_data.get('value')
    
    if not plan_type:
        # Se não tem no contexto, extrair do callback_data
        if query.data == "plan_monthly":
            plan_type = "monthly"
            plan_name = "Mensal"
            value = config.ASAAS_PRICE_MONTHLY
        elif query.data == "plan_yearly":
            plan_type = "yearly"
            plan_name = "Anual"
            value = config.ASAAS_PRICE_YEARLY
        else:
            await query.edit_message_text("❌ Erro: plano não identificado.")
            return
    
    # Salvar no contexto
    context.user_data['plan_type'] = plan_type
    context.user_data['plan_name'] = plan_name
    context.user_data['value'] = value
    
    # Mostrar opções de pagamento
    message = (
        f"💳 Forma de Pagamento - Plano {plan_name}\n\n"
        f"💰 Valor: R$ {value:.2f}\n\n"
        "Escolha como deseja pagar:"
    )
    
    keyboard = [
        [
            InlineKeyboardButton("📱 Pix (QR Code)", callback_data=f"pix_{plan_type}"),
        ],
        [
            InlineKeyboardButton("💳 Checkout (Cartão/Pix)", callback_data=f"checkout_{plan_type}"),
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(message, reply_markup=reply_markup)

async def chat_join_request(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler para join requests do grupo"""
    request = update.chat_join_request
    telegram_id = request.from_user.id
    
    # Verificar se tem assinatura ativa
    if is_user_subscribed(telegram_id):
        # Aprovar entrada
        try:
            await request.approve()
            # Notificar usuário
            try:
                await context.bot.send_message(
                    chat_id=telegram_id,
                    text="✅ Sua solicitação foi aprovada! Bem-vindo ao grupo privado."
                )
            except:
                pass  # Usuário pode ter bloqueado o bot
        except Exception as e:
            print(f"Erro ao aprovar join request: {e}")
    else:
        # Negar entrada e explicar
        try:
            await request.decline()
            # Notificar usuário
            try:
                await context.bot.send_message(
                    chat_id=telegram_id,
                    text=(
                        "❌ Sua solicitação foi negada.\n\n"
                        "Você precisa de uma assinatura ativa para acessar este grupo.\n\n"
                        "Use /start para assinar."
                    )
                )
            except:
                pass
        except Exception as e:
            print(f"Erro ao negar join request: {e}")

async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Comando /status - Mostra status da assinatura"""
    try:
        telegram_id = update.effective_user.id
        user = get_user_by_telegram_id(telegram_id)
        
        if not user:
            message = (
                "❌ Você ainda não possui uma conta.\n\n"
                "Use /start para criar uma conta e assinar um plano."
            )
            await update.message.reply_text(message)
            return
        
        if not user.subscription:
            message = (
                "❌ Você não possui uma assinatura ativa.\n\n"
                "Use /start para assinar um plano e acessar o grupo privado."
            )
            await update.message.reply_text(message)
            return
        
        sub = user.subscription
        now = datetime.utcnow()
        
        # Status da assinatura
        status_emoji = {
            "active": "✅",
            "canceled": "❌",
            "past_due": "⚠️",
            "unpaid": "❌"
        }
        status_text = {
            "active": "Ativa",
            "canceled": "Cancelada",
            "past_due": "Em Atraso",
            "unpaid": "Não Paga"
        }
        
        emoji = status_emoji.get(sub.status, "❓")
        status = status_text.get(sub.status, sub.status.upper())
        
        # Formatar data
        period_end = sub.current_period_end.strftime("%d/%m/%Y %H:%M") if sub.current_period_end else "N/A"
        
        # Verificar se está em carência
        grace_info = ""
        if sub.grace_period_until:
            if sub.grace_period_until > now:
                days_left = (sub.grace_period_until - now).days
                grace_info = f"\n\n⚠️ Período de carência: {days_left} dia(s) restante(s)\nVence em: {sub.grace_period_until.strftime('%d/%m/%Y %H:%M')}"
            else:
                grace_info = "\n\n❌ Período de carência expirado"
        
        # Verificar se está ativa
        is_active = is_user_subscribed(telegram_id)
        access_status = "✅ Você tem acesso ao grupo privado" if is_active else "❌ Você não tem acesso ao grupo privado"
        
        message = (
            f"{emoji} Status da Assinatura\n\n"
            f"📊 Status: {status}\n"
            f"📅 Vencimento: {period_end}\n"
            f"{grace_info}\n\n"
            f"{access_status}\n\n"
        )
        
        # Adicionar informações adicionais se tiver subscription_id
        if sub.asaas_subscription_id:
            # Tentar buscar informações atualizadas do Asaas
            try:
                asaas_info = get_subscription_info(sub.asaas_subscription_id)
                if asaas_info:
                    value = asaas_info.get("value", 0)
                    if value:
                        message += f"💰 Valor: R$ {value:.2f}\n"
            except Exception as e:
                print(f"Erro ao buscar informações do Asaas: {e}")
        
        # Botão para renovar se cancelada ou vencida
        if sub.status in ["canceled", "unpaid"] or (sub.current_period_end and sub.current_period_end < now):
            keyboard = [[InlineKeyboardButton("🔄 Renovar Assinatura", callback_data="plan_monthly")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            await update.message.reply_text(message, reply_markup=reply_markup)
        else:
            await update.message.reply_text(message)
    except Exception as e:
        print(f"Erro no comando /status: {e}")
        import traceback
        traceback.print_exc()
        try:
            await update.message.reply_text(
                "❌ Erro ao buscar informações da assinatura. Tente novamente mais tarde."
            )
        except:
            pass

async def minha_conta_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Comando /minhaconta - Mostra informações da conta"""
    try:
        telegram_id = update.effective_user.id
        user = get_user_by_telegram_id(telegram_id)
        
        if not user:
            message = (
                "❌ Você ainda não possui uma conta.\n\n"
                "Use /start para criar uma conta."
            )
            await update.message.reply_text(message)
            return
        
        # Informações básicas
        name = user.name or "Não informado"
        cpf_cnpj = user.cpf_cnpj or "Não informado"
        email = user.email or "Não informado"
        created_at = user.created_at.strftime("%d/%m/%Y") if user.created_at else "N/A"
        
        # Status da assinatura
        has_subscription = user.subscription is not None
        is_active = is_user_subscribed(telegram_id)
        
        message = (
            "👤 Minha Conta\n\n"
            f"📝 Nome: {name}\n"
            f"🆔 CPF/CNPJ: {cpf_cnpj}\n"
            f"📧 Email: {email}\n"
            f"📅 Conta criada em: {created_at}\n\n"
        )
        
        if has_subscription:
            sub = user.subscription
            status_emoji = "✅" if is_active else "❌"
            message += (
                f"{status_emoji} Assinatura: {'Ativa' if is_active else 'Inativa'}\n"
                f"📊 Status: {sub.status.upper()}\n"
            )
            if sub.current_period_end:
                message += f"📅 Vencimento: {sub.current_period_end.strftime('%d/%m/%Y %H:%M')}\n"
        else:
            message += "❌ Nenhuma assinatura encontrada\n"
        
        message += "\n💡 Use /status para ver detalhes da assinatura"
        
        await update.message.reply_text(message)
    except Exception as e:
        print(f"Erro no comando /minhaconta: {e}")
        import traceback
        traceback.print_exc()
        try:
            await update.message.reply_text(
                "❌ Erro ao buscar informações da conta. Tente novamente mais tarde."
            )
        except:
            pass

async def ajuda_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Comando /ajuda - Lista comandos disponíveis"""
    try:
        message = (
            "📚 Comandos Disponíveis\n\n"
            "/start - Iniciar bot e ver planos\n"
            "/status - Ver status da sua assinatura\n"
            "/minhaconta - Ver informações da sua conta\n"
            "/ajuda - Mostrar esta mensagem de ajuda\n\n"
            "💡 Dica: Use /start para assinar um plano e acessar o grupo privado!"
        )
        await update.message.reply_text(message)
    except Exception as e:
        print(f"Erro no comando /ajuda: {e}")
        try:
            await update.message.reply_text(
                "❌ Erro ao exibir ajuda. Tente novamente mais tarde."
            )
        except:
            pass

