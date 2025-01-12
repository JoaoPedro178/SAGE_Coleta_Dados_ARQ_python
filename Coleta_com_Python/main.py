from concurrent import futures

import funcoes


if __name__ == "__main__":

    funcoes.limpa_aquivo_de_log()

    PAS_R_ANTES_VIRADA = 'pas_r_2022_01_07_16_31_50.dados'
    PAS_R_DEPOIS_VIRADA = 'pas_r_2022_01_07_16_51_43.dados'
    REGEX_DTHR = r'^2022-.*$' #Em desenvolvimento...
    BIBLIOTECA = 1 #1 - Pandas; 2 - DuckDB
    bh_chave_id = list()
    id_config = funcoes.coleta_id_conf()

    with futures.ProcessPoolExecutor() as executor:
        colata_bh_chave_core_1 = executor.submit(funcoes.coleta_bh_chave, id_config, PAS_R_ANTES_VIRADA, 1)
        colata_bh_chave_core_2 = executor.submit(funcoes.coleta_bh_chave, id_config, PAS_R_DEPOIS_VIRADA, 2)

    bh_chave_id.append(colata_bh_chave_core_1.result())
    bh_chave_id.append(colata_bh_chave_core_2.result())

    if BIBLIOTECA == 1:
        PROCESSOS = {
            1: r'^bhpas_h_[0-9]{4}_[0-9]{2}_[0-9]{2}\.dados$',
            2: r'^bhpas_h_[0-9]{4}_[0-9]{2}_[0-9]{2}\.dados$',
            3: r'^bhpas_h_[0-9]{4}_[0-9]{2}_[0-9]{2}\.dados$',
            4: r'^bhpas_h_[0-9]{4}_[0-9]{2}_[0-9]{2}\.dados$',
            5: r'^bhpas_h_[0-9]{4}_[0-9]{2}_[0-9]{2}\.dados$',
            6: r'^bhpas_h_[0-9]{4}_[0-9]{2}_[0-9]{2}\.dados$',
#            7: r'^bhpas_h_[0-9]{4}_[0-9]{2}_[0-9]{2}\.dados$',
#            8: r'^bhpas_h_[0-9]{4}_[0-9]{2}_[0-9]{2}\.dados$',
#            9: r'^bhpas_h_[0-9]{4}_[0-9]{2}_[0-9]{2}\.dados$',
#            10: r'^bhpas_h_[0-9]{4}_[0-9]{2}_[0-9]{2}\.dados$',
#            11: r'^bhpas_h_[0-9]{4}_[0-9]{2}_[0-9]{2}\.dados$',
#            12: r'^bhpas_h_[0-9]{4}_[0-9]{2}_[0-9]{2}\.dados$',
        }

    if BIBLIOTECA == 2:
        PROCESSOS = {
            1: r'^bhpas_h_[0-9]{4}_[0-9]{2}_[0-9]{2}\.dados$'
        }

    with futures.ProcessPoolExecutor() as executor:
        for numero_processo, regex_bhpas in PROCESSOS.items():
            coleta_dados = executor.submit(funcoes.coleta_dados, bh_chave_id, REGEX_DTHR, regex_bhpas, numero_processo, BIBLIOTECA)
