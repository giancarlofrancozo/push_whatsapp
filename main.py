import os
import requests
import logging
from dotev import load_dotenv
from supabase import create_client


# Configuração do logging, registrando minhas aplicações

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

file_handler = logging.FileHandler('app.log')
file_handler.setLevel(logging.DEBUG)
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)

logger.info('Iniciando a aplicação')

# Carregando o supabase e o zapier
load_dotenv()
SUPABASE_URL = os.getenv('SUPABASE_URL')
SUPABASE_KEY = os.getenv('SUPABASE_KEY')
ZAPIER_INSTANCE_URL = os.getenv('ZAPIER_INSTANCE_URL')
ZAPIER_TOKEN = os.getenv('ZAPIER_TOKEN')

# Criando função para buscar as pessoas no banco de dados do supabase
def buscar_pessoas():
    supabase_client = create_client(SUPABASE_URL, SUPABASE_KEY)
    resposta = (
        supabase_table(pessoas)
        .from_('pessoas')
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
        'telefone': telefone,
        'mensagem': f'Olá, {nome} tudo bem com você'

    }

    try:
        resposta = requests.post (url, json = payload , timeout= 10)
        resposta.raise_for_status()
        logging.info (f'Mensagem enviada para {nome} com o telefone ({telefone})')
        return True
    except requests.exceptions.HTTPError as e:
        logging.error (f'hhtp {resposta.status_code} ao enviar para o {nome} com o telefone ({telefone}): {e}')
    except requests.exceptions.RequestException as e:
        logging.error (f'erro ao enviar a mensagem para {nome} com o telefone ({telefone}: {e})')
        return False


# Função final para o envio das mensagens

def main ():
    logging.info ('Inciaindo o envio das mensagens')

    pessoas = buscar_pessoas()

    if not pessoas:
        logging.warning ('Sem contatos para enviar as mensagens, (Falta de contato do DB)')
        return
    
    logging.info (f'{len(pessoas)} contato(s) encontrado(s)')

    enviar = sum (
        enviar_mensagem(c['telefone'], c ['nome'])
        for c in pessoas

    )

    logging.info (f'Concluido, {enviar}/{len(pessoas)} mensagens enviadas')

if __name__ == '__main__':
    main()