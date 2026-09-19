#ifndef PROCESSADOR_IMAGEM_H
#define PROCESSADOR_IMAGEM_H

#include <opencv2/opencv.hpp>
#include <string>

class ProcessadorImagem {
public:
    // Métodos obrigatórios de Entrada e Saída
    cv::Mat carregarImagem(std::string caminho);
    void salvarImagem(std::string caminho, cv::Mat imagem);

    // Filtros sugeridos (Escolha os que melhor se adaptam ao seu domínio)
    cv::Mat escalaDeCinza(cv::Mat imagem);
    cv::Mat ajustarContraste(cv::Mat imagem, double alfa); // Alfa para contraste
    cv::Mat limiarizacao(cv::Mat imagem, double limiar);   // Binarização (Preto e Branco)

    cv::Mat aplicarNitidez(cv::Mat imagem, double intensidade, int blur = 9);
    cv::Mat binarizacaoAdaptativa(cv::Mat imagem);
};

#endif // PROCESSADOR_IMAGEM_H