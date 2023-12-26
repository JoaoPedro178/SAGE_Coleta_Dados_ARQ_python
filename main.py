import functions
from datetime import datetime

if __name__ == "__main__":
    lista_id = functions.coleta_id_conf()
    print("1 - Antes da virada")
    print("2 - Depois da virada")
    print("3 - Antes/Depois da virada")
    print("0 - Sair")
    while True:
        opcao_menu = int(input(">>> "))
        if opcao_menu in [1,2,3]:
            tempo = datetime.now()
            bh_chave_id_dict = functions.coleta_bh_chave(lista_id, opcao_menu)
            functions.coleta_dados(bh_chave_id_dict, opcao_menu)
            print(datetime.now() - tempo)
            break
        elif opcao_menu == 0:
            break
        else:
            print("Opcao invalida!")

        
