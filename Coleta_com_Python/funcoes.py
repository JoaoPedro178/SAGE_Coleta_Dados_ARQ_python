import pandas as pd
import duckdb as dk
import logging
import os
import re

import caminhos

def cria_estrutura_diretorios():

    diretorios = {
        "RESULTADO": caminhos.RESULTADO,
        "CONFIGURACAO": caminhos.CONFIGURACAO,
        "LOG": caminhos.LOG,
        "BHARQS": caminhos.BHARQS,
        "TEMPORARIO": caminhos.TEMPORARIO
    }

    for nome, caminho in diretorios.items():
        if(os.path.isdir(caminho) == False):
            if(nome == "CONFIGURACAO"):
                os.mkdir(caminho)
                open(f"{caminho}/id", 'a').close()
            os.mkdir(caminho)

#cria_estrutura_diretorios()

logging.basicConfig(
    filename=f'{caminhos.LOG}/coleta.log',
    format='%(levelname)s %(asctime)s %(message)s',
    datefmt='%d/%m/%Y %I:%M:%S %p',
    filemode='a',
    level=logging.INFO
)

def limpa_aquivo_de_log():
    open(f'{caminhos.LOG}/coleta.log', 'w').close()

def coleta_id_conf() -> list:
    """
    Retorno:
        lista_id (list): Lista contendo os identificadores listados no arquivo de configuração(./CONFIG/id)
    """
    buffer_id = list()
    lista_id = list()
    with open(f"{caminhos.CONFIGURACAO}/id", 'r') as f:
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
        resultado(dict): Dicionário contendo os pares {"identificador": "bh_chave"}
    """
    resultado = dict()
    if versao == 1:
        indice_colunas = [3, 5]
    if versao == 2:
        indice_colunas = [3, 11]
    pas_r_dados = [arquivo for arquivo in os.listdir(caminhos.BHARQS) if re.match(rf'^{pas_r}$', arquivo)]
    bh_chave = pd.read_csv(
        f"{caminhos.BHARQS}/{pas_r_dados[0]}",
        sep=',',
        names=["bh_chave","id"],
        usecols= indice_colunas,
        index_col=False,
        encoding="latin-1"
    )
    for i in id:
        buffer = bh_chave[bh_chave['id'].str.contains(fr'^{i}[ \t\r\n\f].*$')].tail(1)
        resultado[buffer['id'].to_string(index=False).strip()] = buffer['bh_chave'].to_string(index=False).strip()
    if versao == 1:
        logging.info("########## Antes da virada ###########")
        for k, v in resultado.items():
            logging.info(f"{k}  ->  {v}")
        logging.info("######################################")
    if versao == 2:
        logging.info("########## Depois da virada ##########")
        for k, v in resultado.items():
            logging.info(f"{k}  ->  {v}")
        logging.info("######################################")
    return resultado

def coleta_dados(bh_chave_id: dict, regex_dthr: str, regex_bhpas: str, processo: int, biblioteca : int):
    """
    Argumentos:
        bh_chave_id (dict): Dicionário contendo os pares {"identificador": "bh_chave"}
        regex_bhpas (str): Expressão regular que será utilizada para encontrar os arquivos bhpas_h*dados
        biblioteca (int): 1 - Pandas; 2 - DuckDB
    """
    bhpas_h_dados = [arquivo for arquivo in os.listdir(caminhos.BHARQS) if re.match(regex_bhpas, arquivo)]
    for arquivo in bhpas_h_dados:
        logging.info(f'Processo {processo}: {arquivo}')
        
        # BHARQS antes da virada
        if re.match(r'^bhpas_h_[0-9]{4}_[0-9]{2}_[0-9]{2}\.dados$', str(arquivo)):
            
            if biblioteca == 1:
                dados = pd.read_csv(
                    f"{caminhos.BHARQS}/{arquivo}",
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
                for id, bh_chave in bh_chave_id[0].items():
                    dados[
                        dados["bh_chave"].str.contains(rf'^{bh_chave}$')].drop(
                            "bh_chave", axis=1).to_csv(
                                f"{caminhos.RESULTADO}/{id}.csv", mode='a', index=False, header=False)   
                    
            if biblioteca == 2:
                dados = dk.read_csv(f"{caminhos.BHARQS}/{arquivo}")
                for id, bh_chave in bh_chave_id[0].items():
                    dados.query("pas_h", f"COPY(SELECT column00 as bh_dthr, column01 as bh_chave, column09 as valor FROM pas_h WHERE bh_chave = {bh_chave}) TO '{caminhos.TEMPORARIO}/{id}.temp' CSV HEADER")
                    with open(f"{caminhos.TEMPORARIO}/{id}.temp") as temp:
                        with open(f"{caminhos.RESULTADO}/{id}.csv", "a") as result:
                            result.write(temp.read())
         
        # BHARQS depois da virada
        if re.match(r'^bhpas_h_[0-9]{4}-[0-9]{2}-[0-9]{2}\.dados$', str(arquivo)):
            
            if biblioteca == 1:
                for dados in pd.read_csv(
                    f"{caminhos.BHARQS}/{arquivo}",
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
                        dados[dados["bh_chave"].str.contains(fr'^{v}$')].drop("bh_chave", axis=1).to_csv(f"{caminhos.RESULTADO}/{k}.csv", mode='a', index=False, header=False)
     
            if biblioteca == 2:
                dados = dk.read_csv(f"{caminhos.BHARQS}/{arquivo}")
                for k, v in bh_chave_id[1].items():                    
                    dados.query("pas_h", f"COPY(SELECT bh_dthr, bh_chave, valor FROM pas_h WHERE bh_chave = {v}) TO '{caminhos.TEMPORARIO}/{k}.temp' CSV HEADER")
                    with open(f"{caminhos.TEMPORARIO}/{k}.temp") as temp:
                        with open(f"{caminhos.RESULTADO}/{k}.csv", "a") as result:
                            result.write(temp.read())
