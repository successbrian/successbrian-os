#!/bin/bash
# llama.cpp build script for Aoostar MACO 24GB (Ryzen 7 6850H + Radeon 680M)
# Target Architecture: gfx1031

set -e

echo "Installing build dependencies..."
sudo apt-get update
sudo apt-get install -y build-essential git cmake python3-pip

# Ensure ROCm compiler is in the path for HIPBLAS
if [ -d "/opt/rocm/bin" ]; then
    export PATH=/opt/rocm/bin:$PATH
    export CXX=/opt/rocm/bin/hipcc
    export CC=/opt/rocm/bin/amdclang
else
    echo "Warning: /opt/rocm/bin not found. Ensure ROCm toolkit is installed before proceeding."
    exit 1
fi

echo "Cloning llama.cpp repository..."
if [ ! -d "llama.cpp" ]; then
    git clone https://github.com/ggml-org/llama.cpp.git
else
    echo "Directory llama.cpp already exists. Pulling latest updates..."
    cd llama.cpp
    git pull origin master
    cd ..
fi

cd llama.cpp

echo "Configuring CMake for HIPBLAS and gfx1031..."
mkdir -p build
cd build

cmake .. \
    -DGGML_HIPBLAS=ON \
    -DAMDGPU_TARGETS=gfx1031 \
    -DCMAKE_BUILD_TYPE=Release

echo "Compiling llama.cpp utilizing all available cores..."
cmake --build . --config Release -j $(nproc)

echo "========================================================"
echo "Build complete."
echo "Binaries (including llama-server) are located in:"
echo "$(pwd)/bin/"
echo "========================================================"