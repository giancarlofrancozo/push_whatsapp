import os
import requests
import logging
from dotenv import load_dotenv
from supabase import create_client, Client


# Configuração do logging, registrando minhas aplicações

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

file_handler = logging.FileHandler('app.log')
file_handler.setLevel(logging.DEBUG)
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)

console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(formatter)
logger.addHandler(console_handler)

logger.info('Iniciando o app')

# Carregando o supabase e o zapier
load_dotenv()
SUPABASE_URL = os.getenv('SUPABASE_URL')
SUPABASE_KEY = os.getenv('SUPABASE_KEY')
ZAPI_INSTANCE = os.getenv('ZAPI_INSTANCE')
ZAPI_TOKEN    = os.getenv('ZAPI_TOKEN')

# Criando função para buscar as pessoas no banco de dados do supabase
def buscar_pessoas() -> list[dict]: 
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    resposta = (
        supabase.table('pessoas')
        .select('nome, telefone')
        .limit(3)
        .execute()

    )
    return resposta.data

#Criando a função para conectar o zapier

def enviar_para_zapier(nome: str, telefone: str) -> bool:

    url = (
        f"https://api.z-api.io/instances/{ZAPI_INSTANCE}"
        f"/token/{ZAPI_TOKEN}/send-text"
    
    )

    payload = {
        'phone': telefone,
        'message': f'Olá, {nome} tudo bem com você?'

    }

    try:
        resposta = requests.post (url, json = payload , timeout= 10)
        resposta.raise_for_status()
        logger.info (f'Mensagem enviada para {nome} com o telefone ({telefone})')
        return True
    except requests.exceptions.HTTPError as e:
        logger.error (f'hhtp {resposta.status_code} ao enviar para o {nome} com o telefone ({telefone}): {e}')
        return False
    except requests.exceptions.RequestException as e:
        logger.error (f'erro ao enviar a mensagem para {nome} com o telefone ({telefone}: {e})')
        return False


# Função final para o envio das mensagens

def main ():
    logger.info ('Inciaindo o envio das mensagens')

    pessoas = buscar_pessoas()

    if not pessoas:
        logger.warning ('Sem contatos para enviar as mensagens, (Falta de contato do DB)')
        return
    
    logger.info (f'{len(pessoas)} contato(s) encontrado(s)')

    enviar = sum (
        enviar_para_zapier(c ['nome'], c['telefone'])
        for c in pessoas

    )

    logger.info (f'Concluido, {enviar}/{len(pessoas)} mensagens enviadas')

if __name__ == '__main__':
    main()