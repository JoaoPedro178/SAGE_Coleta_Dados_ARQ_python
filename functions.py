import pandas as pd
import os
import re
import logging
import paths


logging.basicConfig(
    filename=f'{paths.log}/coleta.log',
    format='%(levelname)s %(asctime)s %(message)s',
    datefmt='%d/%m/%Y %I:%M:%S %p',
    filemode='a',
    level=logging.INFO
)


def coleta_id_conf() -> list:
    """
    Retorno:
        lista_id (list): Lista contendo os identificadores listados no arquivo de configuração(./CONFIG/id)
    """
    buffer_id = list()
    lista_id = list()
    with open(f"{paths.config}/id", 'r') as f:
        for i in f:
            buffer_id.append(i)
    for i in buffer_id:
        i = str(i).strip()
        if re.match(r'^.*\n$', i):
            lista_id.append(i[:(len(i) - 1)])
        else:
            lista_id.append(i)
    return lista_id

def coleta_bh_chave(id: list, pas_r: str, versao: int):
    """
    Argumentos:
        id (list): Lista contendo identificadores
        pas_r (str): Nome do arquivo pas_r*dados onde será realizada a coleta
        versao (int): 1-Antes da virada; 2-Depois da virada

    Retorno:
        result(dict): Dicionário contendo os pares {"identificador": "bh_chave"}
    """
    result = dict()
    if versao == 1:
        indice_colunas = [3, 5]
    if versao == 2:
        indice_colunas = [3, 11]
    pas_r_dados = [f for f in os.listdir(paths.bharqs) if re.match(rf'^{pas_r}$', f)]
    bh_chave = pd.read_csv(
        f"{paths.bharqs}/{pas_r_dados[0]}",
        sep=',',
        names=["bh_chave","id"],
        usecols= indice_colunas,
        index_col=False,
        encoding="latin-1"
    )
    for i in id:
        buffer = bh_chave[bh_chave['id'].str.contains(fr'^{i}[ \t\r\n\f].*$')].tail(1)
        result[buffer['id'].to_string(index=False).strip()] = buffer['bh_chave'].to_string(index=False).strip()
    if versao == 1:
        logging.info("########## Antes da virada ##########")
        for k, v in result.items():
            logging.info(f"{k}  ->  {v}")
        logging.info("######################################")
    if versao == 2:
        logging.info("########## Depois da virada ##########")
        for k, v in result.items():
            logging.info(f"{k}  ->  {v}")
        logging.info("######################################")
    return result

def coleta_dados(bh_chave_id: dict, regex_dthr: str, regex_bhpas: str, out_dir: str, processo: int):
    """
    Argumentos:
        bh_chave_id (dict): Dicionário contendo os pares {"identificador": "bh_chave"}
        regex_dthr (str): Expressão regular que será utilizada na coluna "bh_dthr"
        regex_bhpas (str): Expressão regular que será utilizada para encontrar os arquivos bhpas_h*dados
        out_dir (str): Diretório para onde será enviada a coleta
    """
    bhpas_h_dados = [f for f in os.listdir(paths.bharqs) if re.match(regex_bhpas, f)]    
    for f in bhpas_h_dados:
        logging.info(f'Processo {processo}: {f}')
        if re.match(r'^bhpas_h_[0-9]{4}_[0-9]{2}_[0-9]{2}\.dados$', str(f)): # BHARQS antes da virada
            dados = pd.read_csv(
                f"{paths.bharqs}/{f}",
                sep=',',
                usecols=[0, 1, 9],
                names=["bh_dthr", "bh_chave", "valor"],
                index_col=False,
                dtype={
                    'bh_chave': 'category',
                    'bh_dthr': 'category',
                    'valor': 'Float32'
                })
            dados = dados[dados['bh_dthr'].str.contains(regex_dthr)]
            for k, v in bh_chave_id[0].items():
                dados[dados["bh_chave"].str.contains(rf'^{v}$')].drop("bh_chave", axis=1).to_csv(f"{out_dir}/{k}.csv", mode='a', index=False, header=False)   
        if re.match(r'^bhpas_h_[0-9]{4}-[0-9]{2}-[0-9]{2}\.dados$', str(f)): # BHARQS depois da virada
            for dados in pd.read_csv(
                f"{paths.bharqs}/{f}",
                sep=',',
                usecols=[0, 2, 8],
                index_col=False,
                dtype={
                    'bh_dthr': 'category',
                    'bh_chave': 'category',
                    'valor': 'Float32'
                    },
                chunksize=2000000
                ):
                dados = dados[dados['bh_dthr'].str.contains(regex_dthr)]
                for k, v in bh_chave_id[1].items():
                    dados[dados["bh_chave"].str.contains(fr'^{v}$')].drop("bh_chave", axis=1).to_csv(f"{out_dir}/{k}.csv", mode='a', index=False, header=False)
