import pandas as pd
import os
import re
import logging
import paths
import glob


logging.basicConfig(
    filename=f'{paths.log_dir}/coleta.log',
    #encoding='utf-8',
    format='%(levelname)s %(asctime)s %(message)s',
    datefmt='%d/%m/%Y %I:%M:%S %p',
    filemode='w',
    level=logging.INFO
)

def limpa_temp() -> None:
    logging.debug(f'limpa_temp: inicializado')
    files = glob.glob(f'{paths.temp_dir}/*')
    logging.debug(f'limpa_temp: files = {files}')
    for f in files:
        logging.debug(f'limpa_temp: f = {f}')
        os.remove(f)
    logging.debug(f'limpa_temp: finalizado')


def coleta_id_conf() -> list:
    logging.debug(f'coleta_id_conf: inicializado')
    buffer_id = list()
    lista_id = list()
    with open(f"{paths.config_dir}/id", 'r') as f:
        logging.debug(f'coleta_id_conf: lista_id = {lista_id}')
        for i in f:
            buffer_id.append(i)
    for i in buffer_id:
        i = str(i).strip()
        if re.match(r'^.*\n$', i):
            lista_id.append(i[:(len(i) - 1)])
        else:
            lista_id.append(i)
    logging.debug(f'coleta_id_conf: lista_id = {lista_id}')
    logging.debug(f'coleta_id_conf: finalizado')
    return lista_id


def coleta_bh_chave(id: list, opcao: int) -> dict:
    """
    Opções:
        1 - Antes da virada
        2 - Depois da virada
        3 - Antes/Depois da virada
    """
    logging.debug(f'coleta_bh_chave: inicializado')
    limpa_temp()
    buffer_3 = dict()
    nome_colunas = [
        "bh_chave",
        "id"
    ]
    if opcao == 1:
        pattern_pas = r'^pas_r_2022_01_07_16_31_50.dados$'
        indice_colunas_pas = [3, 5]
    if opcao == 2:
        pattern_pas = r'^pas_r_2022_01_07_16_51_43.dados$'
        indice_colunas_pas = [3, 11]
    logging.debug(f'coleta_bh_chave: pattern_pas = {pattern_pas}')
    pas_r_dados = [f for f in os.listdir(paths.bharqs_2022_a) if re.match(pattern_pas, f)]
    logging.debug(f'coleta_bh_chave: pas_r_dados = {pas_r_dados}')

    bh_chave = pd.DataFrame(pd.read_csv(
        f"{paths.bharqs_2022_a}/{pas_r_dados[0]}",
        sep=',',
        names=nome_colunas,
        usecols= indice_colunas_pas,
        index_col=False,
        encoding="latin-1"
    ))
    
    for i in id:
        buffer = bh_chave[bh_chave['id'].str.contains(fr'^{i}[ \t\r\n\f].*$')].tail(1)
        logging.debug(f'coleta_bh_chave: buffer = {buffer}')
        with open(f"{paths.temp_dir}/bh_chave_id.csv", 'a') as f:
            buffer.to_csv(f, header=f.tell()==0)

    result = pd.DataFrame(pd.read_csv(
        f"./TEMP/bh_chave_id.csv",
        sep=',',
        usecols=[1, 2],
        encoding="latin-1"
    ))
    
    for i in result.iterrows():
        buffer_2 = i[1].values
        logging.debug(f'coleta_bh_chave: buffer_2 = {buffer_2}')
        bh_chave = str(buffer_2[0])
        logging.debug(f'coleta_bh_chave: bh_chave = {bh_chave}')
        id = str(buffer_2[1]).strip()
        logging.debug(f'coleta_bh_chave: id = {id}')
        buffer_3[id] = bh_chave
        logging.debug(f'coleta_bh_chave: buffer_3 = {buffer_3}')
    result = buffer_3
    logging.debug(f'coleta_bh_chave: result = {result}')
    
    for k, v in result.items():
        logging.info(f'{k} -> {v}')
    return result


def coleta_dados(bh_chaves_id: dict, opcao: int) -> None:
    """
    Opções:
        1 - Antes da virada
        2 - Depois da virada
        3 - Antes/Depois da virada
    """
    pattern_dados = r'^2022-.*$'
    logging.debug(f'coleta_dados: pattern_dados = {pattern_dados}')
    pattern_bhpas = r'^bhpas_h_2022_03.*dados$'
    logging.debug(f'coleta_dados: pattern_bhpas = {pattern_bhpas}')
    nome_colunas_bhpas = [
            "bh_dthr",
            "bh_chave",
            "valor",
        ]
    logging.debug(f'coleta_dados: nome_colunas_bhpas = {nome_colunas_bhpas}')
    bhpas_h_dados = [f for f in os.listdir(paths.bharqs_2022_a) if re.match(pattern_bhpas, f)]
    if opcao == 1:
        indice_colunas_bhpas = [0, 1, 9]
    if opcao == 2:
        indice_colunas_bhpas = [0, 2, 8]
    for f in bhpas_h_dados:
        logging.info(f'Lendo: {f}')
        if opcao == 1:
            dados = pd.DataFrame(pd.read_csv(
                f"{paths.bharqs_2022_a}/{f}",
                sep=',',
                usecols=indice_colunas_bhpas,
                names=nome_colunas_bhpas,
                index_col=False
                )).astype({'bh_chave': 'int32', 'bh_dthr': 'category', 'valor': 'Float32'})
            dados = dados[dados['bh_dthr'].str.contains(pattern_dados)]
            for k, v in bh_chaves_id.items():
                logging.debug(f'coleta_dados: escrevendo: {paths.result_dir}/{k}.csv')
                dados[dados["bh_chave"] == int(v)].drop("bh_chave", axis=1).to_csv(f"{paths.result_dir}/{k}.csv", mode='a', index=False, header=False)
                logging.debug(f'coleta_dados: escrita finalizada: {paths.result_dir}/{k}.csv')
                
        if opcao == 2:
            for dados_csv in pd.read_csv(
                f"{paths.bharqs_2022_a}/{f}",
                sep=',',
                usecols=indice_colunas_bhpas,
                names=nome_colunas_bhpas,
                index_col=False,
                dtype={
                    'bh_dthr': 'category',
                    'bh_chave': 'category',
                    'valor': 'category'
                },
                chunksize=4000000
                ):
                #).astype({'bh_chave': 'int32', 'bh_dthr': 'category', 'valor': 'Float32'})
                dados = pd.DataFrame(dados_csv)
                dados = dados[dados['bh_dthr'].str.contains(pattern_dados)]
                for k, v in bh_chaves_id.items():
                    logging.debug(f'coleta_dados: escrevendo: {paths.result_dir}/{k}.csv')
                    dados[dados["bh_chave"].str.contains(fr'^{v}$')].drop("bh_chave", axis=1).to_csv(f"{paths.result_dir}/{k}.csv", mode='a', index=False, header=False)
                    logging.debug(f'coleta_dados: escrita finalizada: {paths.result_dir}/{k}.csv')
