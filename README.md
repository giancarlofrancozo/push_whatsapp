# Envio de Mensagens via WhatsApp com Python + Supabase + Z-API

Lê contatos cadastrados no Supabase e envia mensagem personalizada
via Z-API para até 3 números.

## Tabela no Supabase

```sql
CREATE TABLE pessoas (
  id       SERIAL PRIMARY KEY,
  nome     VARCHAR(100) NOT NULL,
  telefone VARCHAR(20)  NOT NULL
);
```

## Variáveis de ambiente

Copie `.env.example` para `.env` e preencha:

```env
SUPABASE_URL=https://seu-projeto.supabase.co
SUPABASE_KEY=sua-chave-anon
ZAPI_INSTANCE=seu-instance-id
ZAPI_TOKEN=seu-token
```

## Como rodar

```bash
pip install -r requirements.txt
python main.py
```