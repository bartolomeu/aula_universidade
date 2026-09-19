#ifndef INPUT_SEGURO_H
#define INPUT_SEGURO_H

#include <iostream> 
#include <limits>

double inputSeguroDouble(std::string pergunta);
int inputSeguroInt(std::string pergunta);

template <typename T>
T inputSeguroGenerico(std::string pergunta);

#endif // INPUT_SEGURO_H