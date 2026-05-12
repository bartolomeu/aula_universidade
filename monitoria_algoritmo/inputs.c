#include <stdio.h>

int main(
    // int argc, char const *argv[]
)
{
    char nome[100];
    int idade;
    float altura;

    printf("Digite seu nome:\n");
    fgets(nome, sizeof(nome), stdin);

    printf("Digite a idade:\n");
    scanf("%d", &idade);

    printf("Digite a altura:\n");
    scanf("%f", &altura);

    printf ( "\n Nome : %s \n" , nome ) ;
    printf ( " Idade : %d \n " , idade ) ;
    printf ( " Altura : %.2f \n " , altura ) ;

    return 0;
}