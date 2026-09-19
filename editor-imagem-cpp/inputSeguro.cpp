#include <iostream> 
#include <limits>

double inputSeguroDouble(std::string pergunta){
    double valorDouble;

    while (true) {
        std::cout << pergunta;
        std::cin >> valorDouble;

        // Verifica se o usuário digitou algo inválido (como uma letra)
        if (std::cin.fail()) {
            std::cout << "[⚠️] Entrada invalida! Por favor, digite apenas numeros e ponto (.) para separar as casa decimais .\n\n";
            
            std::cin.clear(); // 1. Limpa a flag de erro do std::cin
            
            // 2. Descarta tudo o que sobrou no buffer (inclusive a letra 'a' e o Enter)
            std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n');
            
            continue; // Volta para o início do loop pedindo o número de novo
        }

        // Se chegou aqui, o valor é um número válido! Sai do loop de validação
        break; 
    }
    return valorDouble;

}

int inputSeguroInt(std::string pergunta){
    int valorInt;

    while (true) {
        std::cout << pergunta;
        std::cin >> valorInt;

        // Verifica se o usuário digitou algo inválido (como uma letra)
        if (std::cin.fail()) {
            std::cout << "[⚠️] Entrada invalida! Por favor, digite apenas numeros.\n\n";
            
            std::cin.clear(); // 1. Limpa a flag de erro do std::cin
            
            // 2. Descarta tudo o que sobrou no buffer (inclusive a letra 'a' e o Enter)
            std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n');
            
            continue; // Volta para o início do loop pedindo o número de novo
        }

        // Se chegou aqui, o valor é um número válido! Sai do loop de validação
        break; 
    }
    return valorInt;

}

// Meu Deus fiz um genérico, será que funciona?? Nunca saberemos !!
template <typename T>
T inputSeguroGenerico(std::string pergunta){
    T valorGenerico;

    while (true) {
        std::cout << pergunta;
        std::cin >> valorGenerico;

        // Verifica se o usuário digitou algo inválido (como uma letra)
        if (std::cin.fail()) {
            std::cout << "[⚠️] Entrada invalida! Por favor, digite apenas numeros.\n\n";
            
            std::cin.clear(); // 1. Limpa a flag de erro do std::cin
            
            // 2. Descarta tudo o que sobrou no buffer (inclusive a letra 'a' e o Enter)
            std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n');
            
            continue; // Volta para o início do loop pedindo o número de novo
        }

        // Se chegou aqui, o valor é um número válido! Sai do loop de validação
        break; 
    }
    return valorGenerico;

}

