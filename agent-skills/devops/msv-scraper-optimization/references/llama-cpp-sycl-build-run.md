# llama.cpp SYCL Build & Run — Intel Arc B70 (DL380)

**Source:** User-provided compilation commands, 2026-08-23

---

## 1. Install Intel Compute Drivers

```bash
sudo apt update
sudo apt install -y intel-opencl-icd intel-level-zero-gpu level-zero clinfo
```

---

## 2. Install oneAPI Base Toolkit

```bash
wget -O- https://apt.repos.intel.com/intel-gpg-keys/GPG-PUB-KEY-INTEL-SW-PRODUCTS.PUB \
  | gpg --dearmor | sudo tee /usr/share/keyrings/oneapi-archive-keyring.gpg > /dev/null

echo "deb [signed-by=/usr/share/keyrings/oneapi-archive-keyring.gpg] https://apt.repos.intel.com/oneapi all main" \
  | sudo tee /etc/apt/sources.list.d/oneAPI.list

sudo apt update
sudo apt install -y intel-basekit build-essential cmake git
```

---

## 3. Compile llama.cpp with SYCL

```bash
source /opt/intel/oneapi/setvars.sh

git clone https://github.com/ggerganov/llama.cpp
cd llama.cpp
mkdir build && cd build

cmake .. -DGGML_SYCL=ON \
  -DCMAKE_C_COMPILER=icx \
  -DCMAKE_CXX_COMPILER=icpx \
  -DCMAKE_BUILD_TYPE=Release

make -j$(nproc)
```

---

## 4. Run Nemotron-3-Ultra 70B Q6 (Dual B70)

```bash
source /opt/intel/oneapi/setvars.sh

./bin/llama-server \
  -m /path/to/nemotron-3-ultra-70b-q6_k.gguf \
  -c 8192 -n 512 \
  --gpu-layers 999 \
  --split-mode row \
  --tensor-split 1.0,1.0 \
  --host 0.0.0.0 --port 8080
```

---

## 5. Production Hardening Additions

### Persistent oneAPI Environment
```bash
# /etc/profile.d/oneapi.sh
source /opt/intel/oneapi/setvars.sh --force
```

### Systemd Service Template
```ini
# /etc/systemd/system/llama-b70@.service
[Unit]
Description=llama.cpp server (B70 dual) - %i
After=network-online.target

[Service]
Type=simple
User=llama
Environment="ONEAPI_DEVICE_SELECTOR=level_zero:0,1"
Environment="SYCL_CACHE_PERSISTENT=1"
Environment="SYCL_PI_LEVEL_ZERO_USE_IMMEDIATE_COMMANDLISTS=1"
ExecStartPre=/bin/bash -c "source /opt/intel/oneapi/setvars.sh"
ExecStart=/home/llama/llama.cpp/build/bin/llama-server \
  -m /models/%i.gguf \
  -c 8192 -n 512 \
  --gpu-layers 999 \
  --split-mode row \
  --tensor-split 1.0,1.0 \
  --host 0.0.0.0 --port 8080 \
  --parallel 4 \
  --cont-batching
Restart=always
RestartSec=10
LimitMEMLOCK=infinity

[Install]
WantedBy=multi-user.target
```

### Critical SYCL Tuning Flags
```bash
export SYCL_PI_LEVEL_ZERO_USE_IMMEDIATE_COMMANDLISTS=1
export SYCL_CACHE_PERSISTENT=1
export ZES_ENABLE_SYSMAN=1
export ONEAPI_DEVICE_SELECTOR=level_zero:0,1
```

### Model Storage (Local NVMe)
```bash
mkdir -p /models  # On 4TB NVMe — avoids network latency
```

### Health Check
```bash
# Add to llama-server args
--metrics --metrics-port 9091
```

### Burn-In Validation (30 min)
```bash
for i in {1..60}; do
  curl -s -X POST http://localhost:8080/completion \
    -H "Content-Type: application/json" \
    -d '{"prompt":"Benchmark: ","n_predict":512,"temperature":0.7}' \
    -w " %{http_code} %{time_total}\n" -o /dev/null
  sleep 30
done | tee burnin-$(date +%s).log
```