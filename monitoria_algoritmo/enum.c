#include <stdio.h>
// Definindo a enumeracao
enum DiasDaSemana 
{
    DOMINGO, // 0
    SEGUNDA, // 1
    TERCA,   // 2
    QUARTA,  // 3
    QUINTA,  // 4
    SEXTA,   // 5
    SABADO   // 6
};

int main()
{
    enum DiasDaSemana hoje = QUINTA;
    if (hoje == QUINTA)
    {
        printf("Hoje é QUINTA ! ( Valor : %d )\n", hoje);
    }
    return 0;
}