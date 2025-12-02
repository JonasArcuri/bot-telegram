# Bot Telegram com Assinaturas Asaas

Bot do Telegram que gerencia acesso a grupo privado baseado em assinaturas do Asaas.

## Funcionalidades

- Verificação de assinatura ao iniciar o bot (`/start`)
- Link de checkout Asaas para não assinantes (suporta cartão e Pix)
- Aprovação automática de join requests para assinantes ativos
- Webhooks do Asaas para gerenciar renovações e cancelamentos
- Remoção automática de usuários sem assinatura (com período de carência)
- CRON job diário para verificação e limpeza

## Configuração Rápida

Para uma configuração detalhada, consulte:
- [SETUP.md](SETUP.md) - Configuração geral do bot
- [GUIA_COMPLETO_WEBHOOKS.md](GUIA_COMPLETO_WEBHOOKS.md) - **Guia completo de webhooks (testes e produção)**
- [BANCOS_GRATUITOS.md](BANCOS_GRATUITOS.md) - **Opções de bancos de dados gratuitos**

1. Copie `.env.example` para `.env` e preencha as variáveis
2. Instale as dependências: `pip install -r requirements.txt`
3. Configure o Asaas (chave de API e webhooks)
4. Execute o bot: `python main.py`

**Importante**: O bot precisa ser administrador do grupo com permissões para aprovar join requests e banir membros.

## Estrutura do Projeto

```
bot-telegram/
├── main.py                 # Arquivo principal
├── config.py              # Configurações
├── database.py            # Modelos e conexão do banco
├── bot_handlers.py        # Handlers do Telegram
├── asaas_service.py       # Integração com Asaas
├── webhook_handler.py     # Webhooks do Asaas
├── cron_jobs.py           # Tarefas agendadas
└── requirements.txt       # Dependências
```

## Fluxo

1. Usuário inicia bot → verifica assinatura
2. Sem assinatura → envia link checkout Asaas (cartão ou Pix)
3. Com assinatura → envia link do grupo privado
4. Join request → bot aprova automaticamente se tiver assinatura
5. Webhooks Asaas → atualiza status de assinatura
6. CRON diário → remove usuários sem assinatura (após carência)

