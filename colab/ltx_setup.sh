#!/bin/bash
# LTX-2.5 (Lightricks) en Colab: repo oficial LTX-2 + pesos por componente. 10-dic-2026.
# Pesos: Lightricks/LTX-2.5 (pide aceptar licencia y HF_TOKEN).
# Licencia LTX-2.x Community: gratis si la empresa factura < US$10 M al año.
set -e
cd /content
[ -d LTX-2 ] || git clone -q --depth 1 https://github.com/Lightricks/LTX-2.git
# Sobre el torch que ya trae Colab (ltx-core pide torch~=2.7 y transformers>=5.8,<5.15); sin natten (opcional).
pip install -q -e LTX-2/packages/ltx-core -e LTX-2/packages/ltx-pipelines "transformers>=5.8,<5.15" 2>&1 | tail -2
pip install -q "huggingface_hub[hf_xet]>=1.5,<2" 2>&1 | tail -1   # transformers 5.x pide hub <2
python -c "import torch, transformers, ltx_pipelines; print('torch', torch.__version__, '| transformers', transformers.__version__, '| GPU', torch.cuda.get_device_name(0))"
python - <<'PY'
import os
from huggingface_hub import hf_hub_download
repo = 'Lightricks/LTX-2.5'
if not os.environ.get('HF_TOKEN'): raise SystemExit('Falta HF_TOKEN: acepta los términos del modelo en Hugging Face y guarda tu token en los Secretos de Colab')
print('pesos de', repo, flush=True)
for f in ['diffusion_models/ltx-2.5-22b-dev-transformer-bf16.safetensors',
          'loras/ltx-2.5-22b-distilled-lora-450-bf16.safetensors',
          'text_encoders/gemma4-12b-with-proj-ltx-2.5-bf16.safetensors',
          'vae/ltx-2.5-video-vae-conv-bf16.safetensors',
          'vae/ltx-2.5-audio-vae-bf16.safetensors',
          'latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors']:
    p = hf_hub_download(repo, f, local_dir='/content/ltxw')
    print('OK', f, round(os.path.getsize(p) / 1e9, 1), 'GB', flush=True)
PY
echo LISTO_SETUP_LTX
