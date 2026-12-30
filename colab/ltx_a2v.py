# LTX-2.5 audio a video (A2VidPipelineTwoStage): imagen del plano + voz EXACTA (la voz no se regenera). 10-dic-2026.
# uso: python ltx_a2v.py trabajos.json [ANCHO=704] [ALTO=1280] [SEMILLA=42] [OFFLOAD=cpu|none] [LORA_EXTRA:fuerza ...]
# json: [[nombre, imagen, voz_wav (ESTÉREO 48 kHz: el VAE de audio pide 2 canales), prompt_en], ...]  -> /content/x_<nombre>.mp4 (24 fps, con la voz original)
import json, os, sys, time, subprocess
J = json.load(open(sys.argv[1]))
W = sys.argv[2] if len(sys.argv) > 2 else '704'; H = sys.argv[3] if len(sys.argv) > 3 else '1280'
SEED = sys.argv[4] if len(sys.argv) > 4 else '42'; OFF = sys.argv[5] if len(sys.argv) > 5 else 'cpu'
EXTRA = sys.argv[6:]
R = '/content/ltxw/'
for nombre, img, voz, prompt in J:
    out = f'/content/x_{nombre}.mp4'
    if os.path.exists(out): print('ya estaba', out); continue
    d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'/content/{voz}']))
    cmd = ['python', '-m', 'ltx_pipelines.a2vid_two_stage',
           '--transformer-path', R + 'diffusion_models/ltx-2.5-22b-dev-transformer-bf16.safetensors',
           '--text-encoder-path', R + 'text_encoders/gemma4-12b-with-proj-ltx-2.5-bf16.safetensors',
           '--video-vae-path', R + 'vae/ltx-2.5-video-vae-conv-bf16.safetensors',
           '--audio-vae-path', R + 'vae/ltx-2.5-audio-vae-bf16.safetensors',
           '--spatial-upsampler-path', R + 'latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors',
           '--distilled-lora', R + 'loras/ltx-2.5-22b-distilled-lora-450-bf16.safetensors',
           '--prompt', prompt, '--image', f'/content/{img}', '0', '1.0',
           '--audio-path', f'/content/{voz}', '--audio-max-duration', f'{d + 0.05:.2f}',
           '--width', W, '--height', H, '--frame-rate', '24', '--seed', SEED,
           '--quantization', 'fp8-cast', '--offload', OFF, '--output-path', out]
    for e in EXTRA:
        p, s = e.split(':'); cmd += ['--lora', p, s]
    t = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True)
    print(nombre, 'OK' if os.path.exists(out) else 'FALLO', round(time.time() - t), 's', flush=True)
    if not os.path.exists(out): print(r.stdout[-2000:], r.stderr[-4000:], flush=True)
