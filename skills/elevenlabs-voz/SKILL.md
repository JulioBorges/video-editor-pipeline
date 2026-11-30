---
name: elevenlabs-voz
description: Gerar locuções expressivas em português (TTS) para motions/telas e converter a voz de vídeos do Google Flow (Voice Changer / Speech-to-Speech) usando a API ElevenLabs com a voz clonada definida em ELEVENLABS_VOICE_ID, com fallback automático de workflow para VoiceStudio caso o limite de créditos acabe.
---

# Locução e Voice Changer com ElevenLabs

Leia `AGENTS.md` e `Fluxo de Edicao.md` na raiz do projeto. O conector está em [ferramentas/elevenlabs/elevenlabs_cli.mjs](../../ferramentas/elevenlabs/elevenlabs_cli.mjs) (SDK oficial `@elevenlabs/elevenlabs-js`, chave e IDs carregados de `.env.local` via `node --env-file=.env.local`).

## Parâmetros padrão

- **Voice ID:** valor de `ELEVENLABS_VOICE_ID` no `.env.local` (ID da voz clonada do criador, obtido no painel do ElevenLabs ou em `voices`).
- **TTS (narração de motion e captura de tela):**
  - Modelo padrão: `eleven_v4` (alta expressividade com tags de emoção; não aceita `speed`/`style` na API — o conector aplica `atempo` suave no FFmpeg se `speed != 1.0`).
  - Velocidade padrão: `1.08` (`1.05–1.12` para soar natural e engajante, nunca arrastado ou robótico; aplicada via `atempo` no FFmpeg).
  - `stability`: `0.40–0.50` (menor estabilidade = mais variação emocional natural; evitar valores muito altos, como `0.85+`, que deixam a voz plana).
  - `similarity_boost`: `0.75–0.82`.
  - `style`: `0.15–0.25` (aplicável apenas em modelos legados como `eleven_multilingual_v2`; ignorado automaticamente no `eleven_v4`).
  - `language`: `"pt"`.
- **Voice Changer / Speech-to-Speech (avatar falante pós-Google Flow):**
  - Modelo: `eleven_multilingual_sts_v2` (suporta pt-BR e preserva prosódia, emoção, pausas e lip-sync do vídeo original).
  - `remove_background_noise`: `true` (padrão no conector).
  - Limite da API por requisição: 5 minutos / 50 MB.

## Escrever com emoção e ritmo natural

- Use **tags de emoção** com moderação para guiar a entrega no `eleven_v4`: `[warmly]`, `[enthusiastic]`, `[confident]`, `[curious]`, `[pauses]`, `[smiles]`, `[thoughtful]`.
- Combine com pontuação expressiva (`!`, `...`, frases curtas e diretas, no jeito falado do criador) e grafia por extenso de siglas e números no `text` enviado ao TTS (ex.: "ene-oito-ene", "Vê-Pê-Ésse"), mantendo a grafia técnica correta na tela e nas legendas.
- Não envie marcações visuais de câmera ou edição dentro da fala.

## Gestão de limite e fallback obrigatório para VoiceStudio

Antes de sintetizar um roteiro inteiro, confira sempre o saldo restante:

```bash
node --env-file=.env.local ferramentas/elevenlabs/elevenlabs_cli.mjs quota
```

- **Regra de fallback:** se o saldo for insuficiente ou a API retornar erro de cota/limite (`402` / `429`, código de saída `2` do conector), **mantenha o mesmo workflow** trocando apenas o motor de áudio para o **VoiceStudio** local (perfil definido em `VOICESTUDIO_PROFILE_ID`):
  1. **TTS (motion/tela):** `python3 ferramentas/voicestudio/narrar.py generate <roteiro.json> --out <pasta>` (use velocidade `1.05–1.10x` e pontuação expressiva).
  2. **Voice Changer (pós-Google Flow):** `python3 ferramentas/voicestudio/voice_changer.py --input <clip1.mp4> [--input <clip2.mp4>] --out <final.mp4>` (usa `/convert` com `keep_delivery=true` para preservar ritmo e lip-sync).

## Comandos do conector

```bash
# Validar roteiro sem gastar créditos
node --env-file=.env.local ferramentas/elevenlabs/elevenlabs_cli.mjs tts \
  Projetos/<projeto>/roteiro.json --out Projetos/<projeto>/audio --dry-run

# Gerar WAVs por cena (48 kHz mono 24-bit) + narracao.wav + manifesto.json
node --env-file=.env.local ferramentas/elevenlabs/elevenlabs_cli.mjs tts \
  Projetos/<projeto>/roteiro.json --out Projetos/<projeto>/audio

# Unir clipes do Google Flow (<= 15 s cada) e aplicar Voice Changer no vídeo unido
node --env-file=.env.local ferramentas/elevenlabs/elevenlabs_cli.mjs voice-changer \
  --input Projetos/<projeto>/avatar/c1-p1.mp4 \
  --input Projetos/<projeto>/avatar/c1-p2.mp4 \
  --out Projetos/<projeto>/avatar/c1-voz.wav \
  --remux-video Projetos/<projeto>/avatar/c1-final.mp4
```

## Revisão

Ouça início, fim, pronúncia de termos técnicos, emoção/ritmo e sincronia labial (no Voice Changer) antes de aprovar a entrega. Nunca imprima nem leia `.env.local` no chat.
