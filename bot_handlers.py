from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler, MessageHandler, filters
import config
import re
from database import get_user_by_telegram_id, is_user_subscribed, update_user_cpf
from asaas_service import create_subscription
from pix_service import create_pix_payment, generate_qr_code
from payment_checker import add_pending_payment

# Estados da conversa
ASKING_CPF = 1

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler para o comando /start"""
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
        # Mostrar opções de pagamento
        await show_payment_options(update, context)
        return ConversationHandler.END
    elif query.data.startswith("pix_"):
        # Escolheu Pix - verificar se tem CPF
        plan_type = query.data.replace("pix_", "")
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
        except Exception as e:
            print(f"Erro ao criar pagamento Pix: {e}")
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
            # Criar assinatura e obter link de checkout
            subscription_data = create_subscription(telegram_id, plan_type)
            payment_link = subscription_data.get("payment_link")
            
            if not payment_link:
                await query.edit_message_text(
                    "❌ Erro ao gerar link de pagamento. Tente novamente mais tarde."
                )
                return
            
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
            
        except Exception as e:
            print(f"Erro ao criar checkout: {e}")
            await query.edit_message_text(
                "❌ Erro ao processar sua solicitação. Tente novamente mais tarde."
            )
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
    
    # Criar pagamento Pix
    try:
        await create_pix_payment_and_send(update, context, telegram_id, plan_type, plan_name, value, cpf_cnpj, user_name)
        return ConversationHandler.END
    except Exception as e:
        print(f"Erro ao criar pagamento Pix: {e}")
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
    
    # Mensagem com instruções
    message = (
        f"💳 Pagamento Pix - Plano {plan_name}\n\n"
        f"💰 Valor: R$ {value:.2f}\n"
        f"📅 Vencimento: {due_date}\n\n"
        "📱 Escaneie o QR Code abaixo ou copie o código Pix:\n\n"
        f"`{pix_copia_cola}`\n\n"
        "⏳ Aguardando confirmação do pagamento..."
    )
    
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
            parse_mode="Markdown"
        )
    else:
        # Se veio de mensagem de texto, responder
        sent_message = await update.message.reply_photo(
            photo=qr_code_image,
            caption=message,
            reply_markup=reply_markup,
            parse_mode="Markdown"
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
    """Handler para botão de copiar código Pix"""
    query = update.callback_query
    
    # Extrair payment_id do callback_data
    payment_id = query.data.replace("copy_pix_", "")
    
    # Buscar código Pix
    from pix_service import get_payment_info
    payment_info = get_payment_info(payment_id)
    
    if payment_info and payment_info.get("pixCopiaECola"):
        pix_code = payment_info.get("pixCopiaECola")
        
        # Responder ao callback
        await query.answer("Código Pix copiado! Verifique a mensagem abaixo.", show_alert=False)
        
        # Enviar código Pix
        await query.message.reply_text(
            f"📋 Código Pix (Copia e Cola):\n\n"
            f"`{pix_code}`\n\n"
            "💡 Cole este código no app do seu banco para pagar.\n\n"
            "⏳ Aguardando confirmação do pagamento...",
            parse_mode="Markdown"
        )
    else:
        await query.answer("Erro ao buscar código Pix. Tente novamente.", show_alert=True)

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

