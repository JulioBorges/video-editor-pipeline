---
name: avatar-falante
description: Gerar clipes curtos do apresentador falando a partir de uma foto de referência usando Google Flow (Omni Flash 1.2, 3–15 s por clipe, frame inicial = foto de referência) seguido de conversão de voz com ElevenLabs Voice Changer (voz em ELEVENLABS_VOICE_ID) ou fallback VoiceStudio Voice Changer, e integrar os MP4s à montagem local.
---

# Avatar falante (Google Flow + ElevenLabs Voice Changer)

Leia `AGENTS.md`, `Fluxo de Edicao.md`, [google-flow](../google-flow/SKILL.md) e [elevenlabs-voz](../elevenlabs-voz/SKILL.md).

**Padrão do fluxo:** Google Flow (Omni Flash 1.2, 3–15 s, frame inicial = foto real de referência) → união das partes (se a fala passar de 15 s) → ElevenLabs Voice Changer (`voiceId: $ELEVENLABS_VOICE_ID`, `eleven_multilingual_sts_v2`).

> **Limitação de uso:** o Google Flow tem limite de créditos/uso. Crie sempre **cenas pequenas** de avatar falante (abertura e fechamento, conforme o workflow padrão), deixando as explicações longas para motion graphics e capturas de tela.

## Etapa 1 — Gerar vídeo no Google Flow (`flow-mcp`)

1. Verifique a sessão e os créditos com `flow_status` (MCP `flow` ou `node ferramentas/google_flow/flow_client.mjs status`). Se não houver projeto aberto, abra um existente ou crie com `flow_new_project`.
2. Use a foto real de referência do apresentador (ex.: `Material Bruto/<projeto>/foto-referencia.png`, ou versão 1920×1080) **sempre como frame inicial** (`first_frame`, modo `Frames`).
3. **Regra de duração (3 a 15 s):**
   - Modelo: **Omni Flash 1.2** (`aspect_ratio: "16:9"` para vídeos horizontais ou `"9:16"` para verticais).
   - Se a fala couber em 3 a 15 segundos, gere um único clipe com a duração estimada exata.
   - Se a fala passar de 15 segundos, divida nas pausas naturais em partes de **3 a 15 segundos**, gere cada parte no Google Flow (encadeando `chain_previous: true` ou mantendo a mesma foto de referência e enquadramento) e una os clipes.
4. Escreva o prompt em inglês descrevendo câmera estática, enquadramento fiel ao frame inicial, expressão natural, mãos fora de quadro, sem legendas/texto na tela (`on_screen_text: false`) e a fala exata em português brasileiro (ver `skills/google-flow/SKILL.md`). Defina no briefing do projeto o sotaque e a naturalidade desejados; o Voice Changer preserva o sotaque do áudio de origem.
5. Salve os clipes baixados (1080p `upscaled` quando aprovado) em `Projetos/<projeto>/avatar/<versao>/`.

## Etapa 2 — Conversão de voz (Voice Changer)

Após unir os clipes do Google Flow (quando houver mais de uma parte), converta a voz do vídeo unido para a voz clonada do criador, preservando ritmo, emoção e sincronia labial:

### Padrão principal: ElevenLabs Voice Changer (`$ELEVENLABS_VOICE_ID`)

1. Confira o saldo antes:
   ```bash
   node --env-file=.env.local ferramentas/elevenlabs/elevenlabs_cli.mjs quota
   ```
2. Una as partes (se houver mais de uma) e aplique o Voice Changer remuxando no vídeo final:
   ```bash
   node --env-file=.env.local ferramentas/elevenlabs/elevenlabs_cli.mjs voice-changer \
     --input Projetos/<projeto>/avatar/v1/c1-parte1.mp4 \
     --input Projetos/<projeto>/avatar/v1/c1-parte2.mp4 \
     --out Projetos/<projeto>/avatar/v1/c1-voz.wav \
     --remux-video Projetos/<projeto>/avatar/v1/c1-final.mp4
   ```

### Fallback quando o limite do ElevenLabs acabar: VoiceStudio Voice Changer (`$VOICESTUDIO_PROFILE_ID`)

Mantenha exatamente o mesmo vídeo gerado no Google Flow e converta a voz localmente no VoiceStudio (`/convert` com `keep_delivery=true`):

```bash
python3 ferramentas/voicestudio/voice_changer.py \
  --input Projetos/<projeto>/avatar/v1/c1-parte1.mp4 \
  --input Projetos/<projeto>/avatar/v1/c1-parte2.mp4 \
  --out Projetos/<projeto>/avatar/v1/c1-final.mp4
```

## Etapa 3 — Revisão e integração

- Inspecione identidade, boca/lip-sync, olhos, mãos, continuidade entre partes e escute o áudio inteiro antes de levar à montagem final.
- Use o MP4 final (`c1-final.mp4`) diretamente na montagem Remotion/FFmpeg sem duplicar a fala embutida.
