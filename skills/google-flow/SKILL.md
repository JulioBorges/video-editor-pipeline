---
name: google-flow
description: Gerar clipes de vídeo de avatar falante (3 a 15 segundos com Omni Flash 1.2 e frame inicial de referência) usando Google Flow via servidor MCP flow-mcp, controlando créditos e integrando à conversão de voz no ElevenLabs (ou fallback VoiceStudio).
---

# Google Flow no pipeline de edição

Baseada em `GTAI-1/flow-mcp`, `cmate0s/google-flow-skill` e `zysilm/video-producer-skill`, adaptada ao pipeline deste projeto.

## Ferramentas e conexão

- **Servidor MCP:** `flow` registrado no cliente MCP (por exemplo, `~/.gemini/config/mcp_config.json`), apontando para o `dist/index.js` da sua instalação do `flow-mcp` (por exemplo, `~/flow-mcp/dist/index.js`), com um perfil Chrome dedicado para a sessão.
- **Tools MCP principais:** `flow_status`, `flow_new_project`, `flow_generate`, `flow_wait`, `flow_assets`, `flow_download`, `flow_assemble`, `flow_retry`, `flow_cancel`.
- **Cliente HTTP local (quando o daemon `flow-mcp` já estiver rodando em `127.0.0.1:8787`):** `node ferramentas/google_flow/flow_client.mjs <status|new-project|assets|call>`.
- **Sessão:** se `signedIn` for `false`, rode `npm run login` na instalação do `flow-mcp` e faça o login manualmente no navegador (nunca digite senhas pelo agente). Se `inProject` for `false`, abra um projeto no Flow ou crie um com `flow_new_project`.

## Regras para avatar falante

1. **Modelo e duração:** usar **Omni Flash 1.2** com duração variável de **3 a 15 segundos** por clipe (respeitando o teto de 15 s do Google Flow).
2. **Frame inicial obrigatório:** sempre informar a **foto real de referência do apresentador** como `first_frame` (ex.: `Material Bruto/<projeto>/foto-referencia.png`, ou versão 1920×1080), em modo **Frames** (`16:9` para vídeos horizontais, `9:16` para verticais).
3. **Falas maiores que 15 segundos:** dividir nas pausas naturais em blocos de **3 a 15 segundos**, gerar cada clipe no Google Flow (encadeando `chain_previous: true` ou usando a mesma foto de referência com enquadramento idêntico) e unir os vídeos antes da conversão de voz.
4. **Economia de créditos (limitação de uso do Flow):**
   - Manter cenas de avatar falante **curtas e pontuais** (abertura e fechamento, conforme o workflow padrão).
   - Sempre conferir o plano/créditos com `flow_status` e usar `max_credits` em `flow_generate` para não gastar acima do esperado.
   - Gerar `variants: 1` (`x1`) por padrão; usar `download_quality: "upscaled"` (1080p) quando aprovado.
   - Desativar legendas nativas do Flow (`on_screen_text: false`, padrão do `flow-mcp`) para evitar texto borrado ou alucinado na imagem.

## Fórmula de prompt para avatar falante (Omni Flash 1.2)

Escreva o prompt de direção em **inglês** com a fala exata em **português brasileiro** (usando dois-pontos sem aspas se o Flow tentar gerar legendas):

- **Estrutura:** `[Cinematography] + [Subject & Action] + [Dialogue in Brazilian Portuguese] + [Audio/Emotion] + [Style & Stability]`
- **Sotaque:** o Voice Changer preserva o sotaque da fala original do vídeo. Defina no prompt o sotaque e a naturalidade desejados, conforme o briefing do projeto (ex.: `natural Brazilian Portuguese, neutral accent, not exaggerated`).
- **Exemplo (com fala genérica):**
  > `Static eye-level medium shot matching the opening frame exactly. The presenter in the opening frame speaks directly to the camera with warm, confident delivery, natural facial expressions, subtle head nods, and natural blinking; hands remain relaxed out of frame. He speaks in natural Brazilian Portuguese, neutral accent, not exaggerated, saying: <fala exata do roteiro>. Emotion: friendly, engaging, clear teacher cadence. Clean studio audio, no background music, no subtitles, no on-screen text, realistic skin texture, warm soft lighting.`

## Pós-processamento obrigatório (Voice Changer)

Após baixar e unir os clipes do Google Flow (se divididos em partes de até 15 s):
1. Aplicar o **ElevenLabs Voice Changer** (`voiceId` definido em `ELEVENLABS_VOICE_ID`, `eleven_multilingual_sts_v2`) via `ferramentas/elevenlabs/elevenlabs_cli.mjs voice-changer` com `--remux-video` para substituir o áudio mantendo o vídeo e o lip-sync intactos.
2. Se o limite do ElevenLabs acabar, usar o mesmo workflow com o **VoiceStudio Voice Changer** (`ferramentas/voicestudio/voice_changer.py`, perfil definido em `VOICESTUDIO_PROFILE_ID`, `keep_delivery=true`).
3. Revisar identidade, boca/lip-sync, mãos, continuidade entre partes e áudio inteiro antes de levar à montagem final.
