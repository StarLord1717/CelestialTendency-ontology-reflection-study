#!/bin/bash
# Purpose: RunPod setup: installs vllm, nnsight, plotly, scikit-learn and checks the GPU.
# Used for site page: all GPU runs
# Pod setup with the known fixes (11-27, 11-30). Full output kept in install.log.
set -o pipefail
pip install --ignore-installed --no-deps PyJWT 2>&1 | tee -a install.log | tail -1        # Debian PyJWT blocks pip
pip install vllm nnsight plotly scikit-learn accelerate 2>&1 | tee -a install.log \
  | grep -vE '^(Requirement already|  Using cached|Collecting|Downloading)'
python -c "import vllm, nnsight, transformers, plotly, sklearn, accelerate, torch; \
a=torch.randn(64,64,device='cuda',dtype=torch.bfloat16); (a@a).sum().item(); \
print('SETUP OK', vllm.__version__, nnsight.__version__, transformers.__version__, torch.__version__)" || { echo 'SETUP FAILED'; exit 1; }
echo "HF_TOKEN=${HF_TOKEN:+set}"
