#include <iostream>
#include <vector>
#include <string>
#include <fstream>
#include <sstream>
#include <cstring>
#include <regex>

using namespace std;

vector<string> string_para_vetor(string texto){

    vector<string> vetor;
    string temp;

    int indice = 0;

    for(int i = 0; i <= texto.size(); i++){

        if(texto[i] != ','){
            temp.push_back(texto[i]);
        }
        if(texto[i] == ',' || texto.size() == i){
            vetor.push_back(temp);
            temp = "";
            indice++;
        }
    }
    return vetor;
}

string le_arquivo(string caminho_arquivo){

    ifstream conteudo_arquivo(caminho_arquivo);

    string resultado;
    string linha;

    while(getline(conteudo_arquivo, linha)){
        resultado = resultado + linha + '\n';
    }
    return resultado;
}


string le_pas_r(string caminho_arquivo){

    string conteudo_arquivo = le_arquivo(caminho_arquivo);
    string linha;

    stringstream ss(conteudo_arquivo);

    vector<string> vetor_temporario;

    string resultado;

    while(getline(ss, linha)){
        vetor_temporario = string_para_vetor(linha);
        resultado = resultado + vetor_temporario[3] + ',' + vetor_temporario[5] + '\n';
    }
    return resultado;
}

vector<string> coleta_bh_chave(string conteudo_pas_r, vector<string> lista_id){

    stringstream ss(conteudo_pas_r);

    vector<regex> regex_lista_id;
    vector<string> temporario_bh_chave_id;
    vector<string> resultado;

    string regex_temp;
    string linha;
    string temporario;

    for(int i = 0; i<lista_id.size(); i++){
        regex_temp = lista_id[i] + " *";
        regex_lista_id.push_back(regex(regex_temp));
    }

    while(getline(ss, linha)){

        for(int i = 0; i<regex_lista_id.size(); i++){

            temporario_bh_chave_id = string_para_vetor(linha);
            const char* c = temporario_bh_chave_id[1].c_str();

            if(regex_match(c, regex_lista_id[i])){
                temporario = temporario_bh_chave_id[0] + ',' + temporario_bh_chave_id[1];
                resultado.push_back(temporario);
            }
        }
    }

    sort(resultado.begin(), resultado.end());
    auto it = unique(resultado.begin(), resultado.end());
    resultado.erase(it, resultado.end());

    return resultado;

}

vector<string> le_configuracao(string caminho_arquivo){
    
    string conteudo_arquivo = le_arquivo(caminho_arquivo);
    string linha;

    stringstream ss(conteudo_arquivo);

    vector<string> resultado;

    while(getline(ss, linha)){
        resultado.push_back(linha);
    }

    return resultado;
}

string le_bhpas_h(string caminho_arquivo){

    string conteudo_arquivo = le_arquivo(caminho_arquivo);

    stringstream ss(conteudo_arquivo);

    vector<string> vetor_temporario;

    string resultado;

    for(string linha; getline(ss, linha);){
        vetor_temporario = string_para_vetor(linha);
        resultado = resultado + vetor_temporario[0] + ',' + vetor_temporario[1] + vetor_temporario[11] + '\n';
    }

    return conteudo_arquivo;
}

int main(){
    string caminho_pas_r = "D:/Scripts/Coleta_Dados_SAGE_PAS/BHARQS/pas_r_2022_01_07_16_31_50.dados";
    string caminho_bhpas_h = "D:/Scripts/Coleta_Dados_SAGE_PAS/BHARQS/bhpas_h_2022_03_15.dados";
    string caminho_configuracao = "D:/Scripts/Coleta_Dados_SAGE_PAS/CONFIG/id";
    
    string conteudo_pas_r = le_pas_r(caminho_pas_r);
    //string conteudo_bhpas_h = le_bhpas_h(caminho_bhpas_h);

    vector<string> lista_id = le_configuracao(caminho_configuracao);
    vector<string> bh_chave_id = coleta_bh_chave(conteudo_pas_r, lista_id);

    for(int i = 0; i<bh_chave_id.size(); i++){
        cout << bh_chave_id[i] << endl;
    }

    return 0;
}