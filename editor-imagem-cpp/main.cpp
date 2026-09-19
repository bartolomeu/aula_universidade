#include <opencv2/opencv.hpp> 
#include <iostream> 
#include <filesystem>
#include <vector>
#include <sstream>
#include <utility>
#include "ProcessadorImagem.h"
#include "inputSeguro.h"

using namespace cv; 
using namespace std; 

// Declarando funções que estão redefinida abaixo do main p/ não dar erro !!
std::string escolhaImagem(std::string folderPath);
std::string nomeFileSaida(std::string pathOriginal, int opcao, double intensidade = -1, int blur =-1 );
void fritaGPU();

// Declarando constantes de configuração
std::string PASTA_ENTRADA = "entrada"; //SEM A BARRA
std::string PASTA_SAIDA = "saida/"; //COM A BARRA

int main() { 
    int opcao;
    
    std::cout << "=== MENU PRINCIPAL ===" << std::endl;
    std::cout << "1. Aplicar Escala de Cinza" << std::endl;
    std::cout << "2. Aplicar Nitidez" << std::endl;
    std::cout << "21. Aplicar Nitidez em Lote" << std::endl;
    std::cout << "3. Ajustar Contraste" << std::endl;
    std::cout << "4. Limiarização / Binarização" << std::endl;
    std::cout << "99. Encerrar Programa" << std::endl;
    
    //seta Classes
    ProcessadorImagem processador;
    // cv::Mat imgOriginal = processador.carregarImagem("entrada/image.jpeg");
    
    
    opcao = inputSeguroInt("Escolha uma opcao: ");
    switch (opcao)
    {
        case 1:
        {
            std::string filePath = escolhaImagem(PASTA_ENTRADA);
            cv::Mat imgOriginal = processador.carregarImagem(filePath);

            if (imgOriginal.empty()) {
                std::cout << "Imagem Vazia ?!?" << std::endl;
                return 1;
            }

            cv:Mat imgCinza = processador.escalaDeCinza(imgOriginal);
            
            std::string pathSaida = nomeFileSaida(filePath,opcao);

            processador.salvarImagem(pathSaida, imgCinza);
            return 0;
        }
        break;

        case 2:
        {
            double intensidade = inputSeguroDouble("Escolha a intencidade: (1.5)");            
            int blur = inputSeguroInt("Escolha o blur: (9)");
    
            if(blur % 2 == 0){
                std::cout << "O Blur deve ser impar, vou considerar o valor " << ++blur << std::endl;
            }
            std::string filePath = escolhaImagem(PASTA_ENTRADA);
            cv::Mat imgOriginal = processador.carregarImagem(filePath);
            
            if (imgOriginal.empty()) {
                std::cout << "Arquivo vazio" << std::endl;
            }
            // 1. Aplica a nitidez para recuperar o contorno das letras tirando o borrão
            cv::Mat imgNitida = processador.aplicarNitidez(imgOriginal, intensidade, blur); 
            
            // 2. Transforma em PB perfeito separando o texto do fundo estragado pelo desfoque
            cv::Mat imgFinal = processador.binarizacaoAdaptativa(imgNitida);

            std::string pathSaida = nomeFileSaida(filePath,opcao, intensidade, blur);
            
            // 3. Salva o resultado final com um nome descritivo (Requisito do projeto!)
            processador.salvarImagem(pathSaida, imgFinal);
        }
        break;

        case 21:
            fritaGPU();
        break;

        case 3:
        {
            std::string filePath = escolhaImagem(PASTA_ENTRADA);
            cv::Mat imgOriginal = processador.carregarImagem(filePath);

            if (imgOriginal.empty()) {
                std::cout << "Imagem Vazia ?!?" << std::endl;
                return 1;
            }

            double contraste = inputSeguroDouble("Insira o valor para contraste (-1 inverte, 1 mantém original, recomendado: 1.1 ~ 3):");

            cv::Mat imgAlterada = processador.ajustarContraste(imgOriginal, contraste);
            std::string pathSaida = nomeFileSaida(filePath,opcao, contraste);
            processador.salvarImagem(pathSaida, imgAlterada);
        }
        break;

        case 4:
        {
            std::string filePath = escolhaImagem(PASTA_ENTRADA);
            cv::Mat imgOriginal = processador.carregarImagem(filePath);

            if (imgOriginal.empty()) {
                std::cout << "Imagem Vazia ?!?" << std::endl;
                return 1;
            }
            double limiar = inputSeguroDouble("Insira o valor para o limiar (0 ~ 255, recomendado 50 ~ 200):");

            cv::Mat imgAlterada = processador.limiarizacao(imgOriginal, limiar);
            std::string pathSaida = nomeFileSaida(filePath,opcao, limiar);
            processador.salvarImagem(pathSaida, imgAlterada);
        }
        break;

        case 99:
            std::cout << "Até Logo !!"<< std::endl;
        break;
    
        default:
            std::cout << "Ops, opção " << opcao << " é inválida" << std::endl;
        break;
    }
    
    return 0;     
} 

std::string escolhaImagem(std::string folderPath){
    if(! std::filesystem::exists(folderPath) || !std::filesystem::is_directory(folderPath)){
        std::cout << "Não existe a pasta '" << folderPath << "'" << std::endl;
        return "";
    }
    std::cout << "Arquivos na pasta '"<< folderPath <<"'" << std::endl;

    int contador = 1;
    std::vector<std::string> listaArquivos;
    for(const std::filesystem::directory_entry& arquivo : std::filesystem::directory_iterator(folderPath)){
        if(std::filesystem::is_regular_file(arquivo.path())){
            std::cout << contador << " - " << arquivo.path().filename().string() << std::endl;
            contador ++;
            listaArquivos.push_back(arquivo.path().string());
        }
    }
    if(contador == 1){
        std::cout << "Não há arquivos na pasta " << folderPath <<std::endl;
        return "";
    }

    std::stringstream msg;
    msg << "Escolha seu aquivo: (entre "<< 1 << " e " << (contador - 1) << ")";
    int choosen = inputSeguroInt(msg.str());

    if(choosen < 0 || choosen > contador){
        std::cout << "A opção '"<<choosen<<"' é inválida";
        return "";
    }

    return listaArquivos[(choosen-1)];
}

std::string nomeFileSaida(std::string strPathOriginal, int opcao, double intensidade, int blur)
{
    std::filesystem::path pathOriginal(strPathOriginal);

    std::string nomeAntigo = pathOriginal.stem();
    std::string extensao = pathOriginal.extension().string();

    std::array<std::string, 4> tiposFiltro = {"cinza", "foco", "contraste", "limiar"};
    std::string filtroEscolhido = tiposFiltro[opcao -1];

    std::string complemento = "";
    //opções 2, 3, 4 usam intensidade !!
    if(opcao > 1){
        std::stringstream stringStream;
        stringStream << "-" << intensidade;
        complemento = stringStream.str();
    }
    // opção 2 usa intensidade e blur !!
    if(opcao == 2){
        std::stringstream stringStream;
        stringStream << complemento << "-" << blur;
        complemento = stringStream.str();
    }

    std::string saida = PASTA_SAIDA + nomeAntigo + "-" + filtroEscolhido + complemento + extensao;

    return saida;
}

void fritaGPU(){
    std::vector<std::string> possiveisArquivos;
    std::array<double,12> possiveisIntensidades = {1, 1.1, 1.3, 1.5, 1.7, 1.9, 2.1, 2.3, 2.5, 2.7, 2.7, 2.9};
    // std::array<double,2> possiveisIntensidades = {1, 1.1}; //valor p/ teste menor
    std::array<int,10> possiveisBlur = {1, 3, 5, 7, 9, 11, 13, 15, 17, 19};
    // std::array<int,2> possiveisBlur = {1, 3}; //valor p/ teste menor

    for(const std::filesystem::directory_entry& arquivo : std::filesystem::directory_iterator(PASTA_ENTRADA)){
        if(std::filesystem::is_regular_file(arquivo.path())){
            possiveisArquivos.push_back(arquivo.path().string());
        }
    }

    if(possiveisArquivos.size() == 0){
        std::cout << "Não achei arquivos. interrompendo a execução!";
        return;
    }

    // Espaço das variaveis reservadas, p/ agilizar processamento
    ProcessadorImagem processador;
    cv::Mat imgOriginal;
    cv::Mat imgNitida;
    cv::Mat imgFinal;
    std::string pathSaida;
    
    //interar
    for (const auto& filePath : possiveisArquivos) {
        imgOriginal = processador.carregarImagem(filePath); // Otimização => carregarImagem é executado menos vezes

        for (const auto& intensidade : possiveisIntensidades) {
            for (const auto& blur : possiveisBlur) {

                // não quebre meu pc !!
                imgNitida = processador.aplicarNitidez(imgOriginal, intensidade, blur); 
                imgFinal = processador.binarizacaoAdaptativa(imgNitida);
                pathSaida = nomeFileSaida(filePath, 2, intensidade, blur);
                processador.salvarImagem(pathSaida, imgFinal);

            }
        }        
    }

}