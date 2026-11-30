# Conector ElevenLabs (TTS + Voice Changer)

Conector do pipeline de áudio do projeto, usando `@elevenlabs/elevenlabs-js` e as variáveis de `.env.local`: `ELEVENLABS_API_KEY` (chave da API) e `ELEVENLABS_VOICE_ID` (ID da voz clonada). Copie `.env.example` para `.env.local` e preencha os valores; nunca versione esse arquivo.

- **Voice ID padrão:** valor de `ELEVENLABS_VOICE_ID` (ou `--voice-id` na linha de comando).
- **TTS (narrações de motion e tela):** padrão `eleven_v4` (tags de emoção + `stability`/`similarity_boost`; velocidade aplicada via `atempo` suave no FFmpeg quando `speed != 1.0`).
- **Voice Changer (avatar falante pós-Google Flow):** `eleven_multilingual_sts_v2` com `remove_background_noise=true`, preservando tempo, ritmo, emoção e lip-sync do vídeo original.

Dependências: Node.js 18 ou superior, FFmpeg/ffprobe e, dentro de `ferramentas/`, `npm install`.

## Comandos

Sempre carregue `.env.local` sem imprimir a chave:

```bash
# 1. Conferir saldo/limite de caracteres antes de gerar
node --env-file=.env.local ferramentas/elevenlabs/elevenlabs_cli.mjs quota

# 2. Listar vozes disponíveis e confirmar o ELEVENLABS_VOICE_ID
node --env-file=.env.local ferramentas/elevenlabs/elevenlabs_cli.mjs voices

# 3. Validar roteiro.json sem gastar créditos (--dry-run)
node --env-file=.env.local ferramentas/elevenlabs/elevenlabs_cli.mjs tts \
  Projetos/<projeto>/roteiro.json --out Projetos/<projeto>/audio --dry-run

# 4. Gerar locução por cena (WAV 48 kHz mono 24-bit + narracao.wav + manifesto.json)
node --env-file=.env.local ferramentas/elevenlabs/elevenlabs_cli.mjs tts \
  Projetos/<projeto>/roteiro.json --out Projetos/<projeto>/audio

# 5. Voice Changer em 1 ou mais vídeos do Google Flow (une as partes e troca a voz mantendo o vídeo)
node --env-file=.env.local ferramentas/elevenlabs/elevenlabs_cli.mjs voice-changer \
  --input Projetos/<projeto>/avatar/c1-parte1.mp4 \
  --input Projetos/<projeto>/avatar/c1-parte2.mp4 \
  --out Projetos/<projeto>/avatar/c1-voz.wav \
  --remux-video Projetos/<projeto>/avatar/c1-final.mp4
```

## Fallback quando acabar o limite do ElevenLabs

O CLI sai com código `2` quando detecta saldo insuficiente ou limite atingido (`402`/`429`). Nesse caso, use o mesmo workflow com o **VoiceStudio** local:
- **TTS (motion/tela):** `python3 ferramentas/voicestudio/narrar.py generate <roteiro.json> --out <pasta>` (perfil definido em `VOICESTUDIO_PROFILE_ID`, velocidade `1.05–1.10x`).
- **Voice Changer (pós-Google Flow):** `python3 ferramentas/voicestudio/voice_changer.py --input <clip1.mp4> [--input <clip2.mp4>] --out <final.mp4>`.
