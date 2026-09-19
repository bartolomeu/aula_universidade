#!/bin/bash

# Garante que o script pare imediatamente se qualquer comando falhar
set -e

echo "====================================="
echo "  Iniciando a Limpeza e Compilação   "
echo "====================================="

# 1. Verifica se a pasta build existe, se não, cria
if [ ! -d "build" ]; then
    echo "[ℹ️] Pasta 'build' não encontrada. Criando..."
    mkdir build
fi

# 2. Entra na pasta build
cd build

echo "[🧹] Limpando resíduos de compilações anteriores..."
# Remove de forma segura os arquivos antigos e pastas temporárias do CMake
find . -mindepth 1 ! -name 'entrada' ! -name 'saida' -exec rm -rf {} +

echo "[🛠️] Executando CMake..."
cmake ..

echo "[🚀] Compilando o projeto..."
make

echo "====================================="
echo "  ✨ Compilação concluída com sucesso! "
echo "====================================="
