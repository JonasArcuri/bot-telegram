from sqlalchemy import create_engine, Column, Integer, BigInteger, String, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import config

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True)
    telegram_id = Column(BigInteger, unique=True, nullable=False, index=True)
    asaas_customer_id = Column(String, unique=True, index=True)  # Renomeado de stripe_customer_id
    cpf_cnpj = Column(String, nullable=True)  # CPF/CNPJ para pagamentos Pix
    name = Column(String, nullable=True)  # Nome do usuário
    email = Column(String, nullable=True)  # Email (opcional)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relacionamento
    subscription = relationship("Subscription", back_populates="user", uselist=False)

class Subscription(Base):
    __tablename__ = "subscriptions"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    asaas_subscription_id = Column(String, unique=True, index=True)  # Renomeado de stripe_subscription_id
    status = Column(String, nullable=False)  # active, canceled, past_due, unpaid
    current_period_end = Column(DateTime, nullable=False)
    grace_period_until = Column(DateTime, nullable=True)  # Período de carência
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relacionamento
    user = relationship("User", back_populates="subscription")

# Inicialização do banco
engine = create_engine(config.DATABASE_URL, echo=False)

# Criar tabelas apenas quando necessário (não na importação)
def init_database():
    """Inicializa o banco de dados criando as tabelas se não existirem"""
    try:
        Base.metadata.create_all(engine)
        print("✅ Banco de dados inicializado com sucesso")
        return True
    except Exception as e:
        error_msg = str(e).lower()
        print(f"❌ Erro ao inicializar banco de dados: {e}")
        print("\n💡 Verifique:")
        print("   1. Se a URL do banco está correta no .env")
        print("   2. Se o banco Supabase está ativo (não pausado)")
        print("      → Acesse: https://supabase.com/dashboard e clique em 'Resume' se pausado")
        print("   3. Se há conexão com a internet")
        print("   4. Para usar SQLite temporariamente, altere no .env:")
        print("      DATABASE_URL=sqlite:///bot.db")
        
        # Se for erro de conexão (não crítico), permitir continuar com SQLite
        if "could not translate host name" in error_msg or "name or service not known" in error_msg:
            print("\n⚠️  Banco Supabase não acessível. Use SQLite temporariamente ou reative o banco no Supabase.")
            raise ConnectionError("Banco de dados não acessível. Verifique se está ativo no Supabase.")
        raise

SessionLocal = sessionmaker(bind=engine)

def get_db():
    """Retorna uma sessão do banco de dados"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_user_by_telegram_id(telegram_id: int):
    """Busca usuário por Telegram ID"""
    db = SessionLocal()
    try:
        return db.query(User).filter(User.telegram_id == telegram_id).first()
    finally:
        db.close()

def get_user_by_asaas_customer(customer_id: str):
    """Busca usuário por Asaas Customer ID"""
    db = SessionLocal()
    try:
        return db.query(User).filter(User.asaas_customer_id == customer_id).first()
    finally:
        db.close()

def is_user_subscribed(telegram_id: int) -> bool:
    """Verifica se usuário tem assinatura ativa (considerando carência)"""
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.telegram_id == telegram_id).first()
        if not user or not user.subscription:
            return False
        
        sub = user.subscription
        now = datetime.utcnow()
        
        # Assinatura ativa
        if sub.status == "active" and sub.current_period_end > now:
            return True
        
        # Em período de carência
        if sub.grace_period_until and sub.grace_period_until > now:
            return True
        
        return False
    finally:
        db.close()

def create_or_update_user(telegram_id: int, asaas_customer_id: str = None, cpf_cnpj: str = None, name: str = None, email: str = None):
    """Cria ou atualiza usuário"""
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.telegram_id == telegram_id).first()
        if not user:
            user = User(
                telegram_id=telegram_id,
                asaas_customer_id=asaas_customer_id,
                cpf_cnpj=cpf_cnpj,
                name=name,
                email=email
            )
            db.add(user)
        else:
            if asaas_customer_id:
                user.asaas_customer_id = asaas_customer_id
            if cpf_cnpj:
                user.cpf_cnpj = cpf_cnpj
            if name:
                user.name = name
            if email:
                user.email = email
        db.commit()
        db.refresh(user)
        return user
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()

def update_user_cpf(telegram_id: int, cpf_cnpj: str):
    """Atualiza CPF/CNPJ do usuário"""
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.telegram_id == telegram_id).first()
        if user:
            user.cpf_cnpj = cpf_cnpj
            db.commit()
            return user
        return None
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()

def update_subscription(
    asaas_subscription_id: str,
    status: str,
    current_period_end: datetime,
    grace_period_until: datetime = None
):
    """Atualiza ou cria assinatura"""
    db = SessionLocal()
    try:
        subscription = db.query(Subscription).filter(
            Subscription.asaas_subscription_id == asaas_subscription_id
        ).first()
        
        if not subscription:
            # Buscar usuário pelo customer_id da subscription (precisa buscar no Asaas)
            # Por enquanto, vamos criar uma função auxiliar
            raise ValueError("Subscription não encontrada. Use update_subscription_by_customer")
        
        subscription.status = status
        subscription.current_period_end = current_period_end
        subscription.grace_period_until = grace_period_until
        subscription.updated_at = datetime.utcnow()
        db.commit()
        return subscription
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()

def update_subscription_by_customer(
    asaas_customer_id: str,
    asaas_subscription_id: str,
    status: str,
    current_period_end: datetime,
    grace_period_until: datetime = None
):
    """Atualiza ou cria assinatura pelo customer_id"""
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.asaas_customer_id == asaas_customer_id).first()
        if not user:
            raise ValueError(f"Usuário não encontrado para customer_id: {asaas_customer_id}")
        
        subscription = db.query(Subscription).filter(
            Subscription.asaas_subscription_id == asaas_subscription_id
        ).first()
        
        if not subscription:
            subscription = Subscription(
                user_id=user.id,
                asaas_subscription_id=asaas_subscription_id,
                status=status,
                current_period_end=current_period_end,
                grace_period_until=grace_period_until
            )
            db.add(subscription)
        else:
            subscription.status = status
            subscription.current_period_end = current_period_end
            subscription.grace_period_until = grace_period_until
            subscription.updated_at = datetime.utcnow()
        
        db.commit()
        db.refresh(subscription)
        return subscription
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()

def get_users_to_remove():
    """Retorna lista de usuários que devem ser removidos (sem assinatura e fora da carência)"""
    db = SessionLocal()
    try:
        now = datetime.utcnow()
        users = db.query(User).join(Subscription).filter(
            (Subscription.status.in_(["canceled", "unpaid", "past_due"])) |
            (Subscription.current_period_end < now)
        ).all()
        
        to_remove = []
        for user in users:
            sub = user.subscription
            # Se não está em carência ou carência expirou
            if not sub.grace_period_until or sub.grace_period_until < now:
                to_remove.append(user)
        
        return to_remove
    finally:
        db.close()

