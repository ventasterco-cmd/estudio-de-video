# Wan 2.2 I2V 14B en Google Colab (GPU L4): convierte imágenes en clips de 5 s, 720x1280.
# Lee /content/tomas.json y las imágenes de /content. Deja /content/<id>.mp4 y /content/clips.zip.
# tomas.json: [{"id":"t1","ini":"t1.png","fin":"t1_fin.png","prompt":"..."}]   "fin", "sem" y "n" son opcionales.
import json, os, shutil, subprocess, sys, time, urllib.request
C = '/content/ComfyUI'; M = C + '/models'; T0 = time.time()
TOPE = int(os.environ.get('TOPE_MIN', '90')) * 60
NEG = ("色调艳丽，过曝，静态，细节模糊不清，字幕，风格，作品，画作，画面，静止，整体发灰，最差质量，低质量，JPEG压缩残留，丑陋的，残缺的，多余的手指，画得不好的手部，"
       "畸形的，形态畸形的肢体，手指融合，静止不动的画面, cartoon, 3d render, plastic skin, extra fingers, extra hands, morphing, flicker, text, crossfade, dissolve")
def log(*a): print(f'[{(time.time()-T0)/60:5.1f} min]', *a, flush=True)
def instala():
    if not os.path.isdir(C): subprocess.run(['git', 'clone', '-q', '--depth', '1', 'https://github.com/Comfy-Org/ComfyUI.git', C], check=True)
    subprocess.run(f'pip install -q -r {C}/requirements.txt && pip install -q -U "huggingface_hub[hf_xet]"', shell=True, check=True)
    from huggingface_hub import hf_hub_download
    R = 'Comfy-Org/Wan_2.2_ComfyUI_Repackaged'; L = 'lightx2v/Wan2.2-Distill-Loras'
    for r, f, d in [(R, 'split_files/diffusion_models/wan2.2_i2v_high_noise_14B_fp8_scaled.safetensors', 'diffusion_models/alto.safetensors'),
                    (R, 'split_files/diffusion_models/wan2.2_i2v_low_noise_14B_fp8_scaled.safetensors', 'diffusion_models/bajo.safetensors'),
                    (R, 'split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors', 'text_encoders/umt5.safetensors'),
                    (R, 'split_files/vae/wan_2.1_vae.safetensors', 'vae/wan.safetensors'),
                    (L, 'wan2.2_i2v_A14b_high_noise_lora_rank64_lightx2v_4step_1022.safetensors', 'loras/alto.safetensors'),
                    (L, 'wan2.2_i2v_A14b_low_noise_lora_rank64_lightx2v_4step_1022.safetensors', 'loras/bajo.safetensors')]:
        d = os.path.join(M, d)
        if not os.path.exists(d): os.makedirs(os.path.dirname(d), exist_ok=True); shutil.move(hf_hub_download(r, f, local_dir='/content/hfdl'), d)
        log('modelo', os.path.basename(d))
def api(p, data=None):
    q = urllib.request.Request('http://127.0.0.1:8188' + p, data=json.dumps(data).encode() if data else None, headers={'Content-Type': 'application/json'})
    return json.loads(urllib.request.urlopen(q, timeout=60).read())
def flujo(c):
    f = {"1": ("UNETLoader", {"unet_name": "alto.safetensors", "weight_dtype": "default"}),
         "2": ("UNETLoader", {"unet_name": "bajo.safetensors", "weight_dtype": "default"}),
         "3": ("LoraLoaderModelOnly", {"model": ["1", 0], "lora_name": "alto.safetensors", "strength_model": 1.0}),
         "4": ("LoraLoaderModelOnly", {"model": ["2", 0], "lora_name": "bajo.safetensors", "strength_model": 1.0}),
         "5": ("ModelSamplingSD3", {"model": ["3", 0], "shift": 5.0}), "6": ("ModelSamplingSD3", {"model": ["4", 0], "shift": 5.0}),
         "7": ("CLIPLoader", {"clip_name": "umt5.safetensors", "type": "wan"}),
         "8": ("CLIPTextEncode", {"text": c['prompt'], "clip": ["7", 0]}), "9": ("CLIPTextEncode", {"text": NEG, "clip": ["7", 0]}),
         "10": ("VAELoader", {"vae_name": "wan.safetensors"}), "11": ("LoadImage", {"image": c['ini']}),
         "12": ("WanFirstLastFrameToVideo", {"positive": ["8", 0], "negative": ["9", 0], "vae": ["10", 0], "start_image": ["11", 0],
                "width": 720, "height": 1280, "length": c.get('n', 81), "batch_size": 1}),
         "13": ("KSamplerAdvanced", {"model": ["5", 0], "add_noise": "enable", "noise_seed": c.get('sem', 113), "steps": 8, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple",
                "positive": ["12", 0], "negative": ["12", 1], "latent_image": ["12", 2], "start_at_step": 0, "end_at_step": 4, "return_with_leftover_noise": "enable"}),
         "14": ("KSamplerAdvanced", {"model": ["6", 0], "add_noise": "disable", "noise_seed": c.get('sem', 113), "steps": 8, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple",
                "positive": ["12", 0], "negative": ["12", 1], "latent_image": ["13", 0], "start_at_step": 4, "end_at_step": 10000, "return_with_leftover_noise": "disable"}),
         "15": ("VAEDecode", {"samples": ["14", 0], "vae": ["10", 0]}), "16": ("SaveImage", {"images": ["15", 0], "filename_prefix": c['id']})}
    if c.get('fin'): f["21"] = ("LoadImage", {"image": c['fin']}); f["12"][1]["end_image"] = ["21", 0]
    return {k: {"class_type": a, "inputs": b} for k, (a, b) in f.items()}
def main():
    tomas = json.load(open('/content/tomas.json'))
    faltan = [x for c in tomas for x in (c['ini'], c.get('fin')) if x and not os.path.exists('/content/' + x)]
    if faltan: sys.exit('Faltan estas imágenes: ' + ', '.join(faltan))
    gpu = subprocess.run('nvidia-smi --query-gpu=name --format=csv,noheader', shell=True, capture_output=True, text=True).stdout.strip()
    if not gpu: sys.exit('No hay GPU. En Colab: Entorno de ejecución > Cambiar tipo > L4')
    log(gpu); instala(); os.makedirs(C + '/input', exist_ok=True)
    for c in tomas:
        for x in (c['ini'], c.get('fin')):
            if x: shutil.copy('/content/' + x, C + '/input/')
    comfy = subprocess.Popen([sys.executable, 'main.py', '--port', '8188', '--disable-auto-launch'], cwd=C, stdout=open('/content/comfy.log', 'a'), stderr=subprocess.STDOUT)
    for _ in range(150):
        time.sleep(2)
        try: api('/system_stats'); break
        except Exception: pass
    else: sys.exit('ComfyUI no arrancó; lee /content/comfy.log')
    hechos = []
    for c in tomas:
        n = c['id']; sal = f'/content/{n}.mp4'
        if os.path.exists(sal): hechos.append(sal); continue
        if time.time() - T0 > TOPE: log('se acabó el tiempo que pusiste (TOPE_MIN); falta', n); break
        t = time.time(); log('empieza', n)
        try:
            pid = api('/prompt', {'prompt': flujo(c)})['prompt_id']
            while True:
                time.sleep(5); h = api('/history/' + pid)
                if pid in h:
                    s = h[pid].get('status', {})
                    if s.get('status_str') == 'error': raise RuntimeError(json.dumps(s)[-900:])
                    if s.get('completed'): break
                if time.time() - t > 2400: raise TimeoutError('más de 40 min')
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '16', '-i', f'{C}/output/{n}_%05d_.png', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', sal], check=True, stdin=subprocess.DEVNULL)
            hechos.append(sal); log('LISTO', n, round(time.time() - t), 's')
        except Exception as e: log('FALLA', n, repr(e)[:900])
    comfy.terminate()
    if hechos: subprocess.run(['zip', '-q', '-0', '-j', '/content/clips.zip', *hechos], check=True)
    log(f'{len(hechos)} de {len(tomas)} clips')
if __name__ == '__main__': main()
