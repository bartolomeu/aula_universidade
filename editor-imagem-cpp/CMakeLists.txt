cmake_minimum_required(VERSION 3.20)
project(edita-imagem)

# 1. Forçar o uso do padrão C++17 ou superior (necessário para o OpenCV moderno)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# 2. Encontrar o pacote do OpenCV no Ubuntu
find_package(OpenCV REQUIRED)

# 3. Vincular os caminhos de inclusão ANTES de declarar o executável
include_directories(${OpenCV_INCLUDE_DIRS})

# 4. Declarar o executável mapeando o arquivo que você está testando (main2.cpp)
# Se você tiver arquivos .cpp de classes, adicione-os aqui também
add_executable(edita-imagem main.cpp inputSeguro.cpp ProcessadorImagem.cpp)

# 5. Linkar as bibliotecas binárias do OpenCV ao executável
target_link_libraries(edita-imagem ${OpenCV_LIBS})