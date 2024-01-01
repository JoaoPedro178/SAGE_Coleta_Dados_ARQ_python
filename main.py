from concurrent import futures
import functions
import paths
import multiprocessing

if __name__ == "__main__":
    
    print(multiprocessing.cpu_count())
    open('./LOG/coleta.log', 'w').close()   # Deleta o conteúdo do coleta.log
    
    REGEX_DTHR=r'^2022-.*$'
    
    REGEX_BHPAS_CORE_1 = r'^bhpas_h_[0-9]{4}_[0-9]{2}_15\.dados$'
    REGEX_BHPAS_CORE_2 = r'^bhpas_h_[0-9]{4}_[0-9]{2}_15\.dados$'
    REGEX_BHPAS_CORE_3 = r'^bhpas_h_[0-9]{4}_[0-9]{2}_15\.dados$'
    REGEX_BHPAS_CORE_4 = r'^bhpas_h_[0-9]{4}_[0-9]{2}_15\.dados$'
    REGEX_BHPAS_CORE_5 = r'^bhpas_h_[0-9]{4}_[0-9]{2}_15\.dados$'
    REGEX_BHPAS_CORE_6 = r'^bhpas_h_[0-9]{4}_[0-9]{2}_15\.dados$'
    
    PAS_R_ANTES_VIRADA = 'pas_r_2022_01_07_16_31_50.dados'
    PAS_R_DEPOIS_VIRADA = 'pas_r_2022_01_07_16_51_43.dados'

    bh_chave_id = list()
    id_config = functions.coleta_id_conf()

    with futures.ProcessPoolExecutor() as executor:
        colata_bh_chave_core_1 = executor.submit(functions.coleta_bh_chave, id_config, PAS_R_ANTES_VIRADA, 1)
        colata_bh_chave_core_2 = executor.submit(functions.coleta_bh_chave, id_config, PAS_R_DEPOIS_VIRADA, 2)

    bh_chave_id.append(colata_bh_chave_core_1.result())
    bh_chave_id.append(colata_bh_chave_core_2.result())


    with futures.ProcessPoolExecutor() as executor:
        coleta_dados_core_1 = executor.submit(functions.coleta_dados, bh_chave_id, REGEX_DTHR, REGEX_BHPAS_CORE_1, paths.result, 1)
        coleta_dados_core_2 = executor.submit(functions.coleta_dados, bh_chave_id, REGEX_DTHR, REGEX_BHPAS_CORE_2, paths.result, 2)
        coleta_dados_core_3 = executor.submit(functions.coleta_dados, bh_chave_id, REGEX_DTHR, REGEX_BHPAS_CORE_3, paths.result, 3)
        coleta_dados_core_4 = executor.submit(functions.coleta_dados, bh_chave_id, REGEX_DTHR, REGEX_BHPAS_CORE_4, paths.result, 4)
        coleta_dados_core_5 = executor.submit(functions.coleta_dados, bh_chave_id, REGEX_DTHR, REGEX_BHPAS_CORE_5, paths.result, 5)
        coleta_dados_core_6 = executor.submit(functions.coleta_dados, bh_chave_id, REGEX_DTHR, REGEX_BHPAS_CORE_6, paths.result, 6)
