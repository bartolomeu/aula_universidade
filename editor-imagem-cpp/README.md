# 1. Remova a pasta de build antiga para limpar o cache
rm -rf build

# 2. Crie uma pasta de build limpa e entre nela
mkdir build && cd build

# 3. Rode o CMake para gerar os arquivos de compilação baseados no novo CMakeLists.txt
cmake ..

# 4. Compile o projeto
make