import os
import requests
import logging
from dotenv import load_dotenv
from supabase import create_client

# Configurando o logger da aplicação
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

formato = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

arquivo_log = logging.FileHandler('app.log')
arquivo_log.setLevel(logging.DEBUG)
arquivo_log.setFormatter(formato)
logger.addHandler(arquivo_log)

saida_console = logging.StreamHandler()
saida_console.setLevel(logging.INFO)
saida_console.setFormatter(formato)
logger.addHandler(saida_console)

logger.info('Iniciando o app')

load_dotenv()
SUPABASE_URL = os.getenv('SUPABASE_URL')
SUPABASE_KEY = os.getenv('SUPABASE_KEY')
ZAPI_INSTANCE = os.getenv('ZAPI_INSTANCE')
ZAPI_TOKEN = os.getenv('ZAPI_TOKEN')

# Função para buscar pessoas no Supabase

def buscar_pessoas() -> list[dict]:
    supabase_client = create_client(SUPABASE_URL, SUPABASE_KEY)
    resposta = (
        supabase_client.table('pessoas')
        .select('nome, telefone')
        .limit(3)
        .execute()
    )
    return resposta.data

# Função para enviar mensagem via Zapier

def enviar_para_zapier(nome: str, telefone: str) -> bool:
    url = (
        f'https://api.z-api.io/instances/{ZAPI_INSTANCE}/token/{ZAPI_TOKEN}/send-text'
    )
    payload = {
        'phone': telefone,
        'message': f'Olá, {nome} tudo bem com você?'
    }

    try:
        resposta = requests.post(url, json=payload, timeout=10)
        resposta.raise_for_status()
        logger.info(f'Mensagem enviada para {nome} com o telefone ({telefone})')
        return True
    except requests.exceptions.HTTPError as err:
        logger.error(f'http {resposta.status_code} ao enviar para {nome} com o telefone ({telefone}): {err}')
    except requests.exceptions.RequestException as err:
        logger.error(f'Erro ao enviar mensagem para {nome} com telefone ({telefone}): {err}')
    return False

# Função principal para envio das mensagens

def main():
    logger.info('Iniciando o envio das mensagens')

    pessoas = buscar_pessoas()
    if not pessoas:
        logger.warning('Sem contatos para enviar as mensagens (Falta de contato no DB)')
        return

    logger.info(f'{len(pessoas)} contato(s) encontrado(s)')

    total_enviadas = sum(
        enviar_para_zapier(pessoa['nome'], pessoa['telefone'])
        for pessoa in pessoas
    )

    logger.info(f'Concluído, {total_enviadas}/{len(pessoas)} mensagens enviadas')

if __name__ == '__main__':
    main()
