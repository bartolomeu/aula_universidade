#include "ProcessadorImagem.h"
#include <iostream>

// Carrega a imagem e valida se deu certo (Requisito Obrigatório)
cv::Mat ProcessadorImagem::carregarImagem(std::string caminho) {
    cv::Mat imagem = cv::imread(caminho);
    if (imagem.empty()) {
        std::cerr << "[Erro] Não foi possível carregar a imagem em: " << caminho << std::endl;
    }
    return imagem;
}

// Salva o resultado final no disco (Requisito Obrigatório)
void ProcessadorImagem::salvarImagem(std::string caminho, cv::Mat imagem) {
    if (!imagem.empty()) {
        cv::imwrite(caminho, imagem);
        std::cout << "[Sucesso] Imagem salva em: " << caminho << std::endl;
    } else {
        std::cerr << "[Erro] Tentativa de salvar uma imagem vazia." << std::endl;
    }
}

// Filtro 1: Escala de Cinza
cv::Mat ProcessadorImagem::escalaDeCinza(cv::Mat imagem) {
    cv::Mat resultado;
    cv::cvtColor(imagem, resultado, cv::COLOR_BGR2GRAY);
    return resultado;
}

// Filtro 2: Ajuste de Contraste (Operação pixel a pixel simplificada pelo OpenCV)
cv::Mat ProcessadorImagem::ajustarContraste(cv::Mat imagem, double alfa) {
    cv::Mat resultado;
    imagem.convertTo(resultado, -1, alfa, 0); // alfa > 1 aumenta o contraste
    return resultado;
}

// Filtro 3: Limiarização / Binarização
cv::Mat ProcessadorImagem::limiarizacao(cv::Mat imagem, double limiar) {
    cv::Mat resultado;
    // Se a imagem não estiver em cinza, converte primeiro para garantir o funcionamento
    if (imagem.channels() > 1) {
        cv::cvtColor(imagem, resultado, cv::COLOR_BGR2GRAY);
    } else {
        resultado = imagem.clone();
    }
    cv::threshold(resultado, resultado, limiar, 255, cv::THRESH_BINARY);
    return resultado;
}

// Filtro 4: Realce de Nitidez (Unsharp Mask)
cv::Mat ProcessadorImagem::aplicarNitidez(cv::Mat imagem, double intensidade, int blur) {
    cv::Mat cinza;
    // Garante que está em escala de cinza primeiro
    if (imagem.channels() > 1) {
        cv::cvtColor(imagem, cinza, cv::COLOR_BGR2GRAY);
    } else {
        cinza = imagem.clone();
    }

    cv::Mat borrada;
    // Aplica um desfoque gaussiano leve na imagem
    cv::GaussianBlur(cinza, borrada, cv::Size(blur, blur), 1.0);

    // Combina a imagem original com a borrada para destacar as bordas (High-pass filter)
    cv::Mat resultado;
    cv::addWeighted(cinza, 1.0 + intensidade, borrada, -intensidade, 0, resultado);

    return resultado;
}

// Filtro 5: Binarização Adaptativa (O "pulo do gato" para legibilidade de texto)
cv::Mat ProcessadorImagem::binarizacaoAdaptativa(cv::Mat imagem) {
    cv::Mat cinza = imagem.clone();
    if (cinza.channels() > 1) {
        cv::cvtColor(cinza, cinza, cv::COLOR_BGR2GRAY);
    }

    cv::Mat resultado;
    // O método ADAPTIVE_THRESH_GAUSSIAN_C calcula o limiar localmente, excelente para texto
    cv::adaptiveThreshold(cinza, resultado, 255, 
                          cv::ADAPTIVE_THRESH_GAUSSIAN_C, 
                          cv::THRESH_BINARY, 11, 2);
    return resultado;
}