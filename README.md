# Pipeline de edição de vídeos

Pipeline editorial para produzir vídeos com apoio de agentes de IA (Claude Code e similares): processo de edição, skills de planejamento e roteiro, conectores de voz e avatar falante, e ferramentas de cor e legendas.

O repositório guarda **somente o processo e as ferramentas**. Material bruto, projetos, exportações, referências e chaves de API ficam fora do Git e são configurados localmente.

## O que tem aqui

| Caminho | Conteúdo |
|---|---|
| `AGENTS.md` | Instruções de projeto para o agente: regras de pasta, qualidade e uso das ferramentas |
| `Fluxo de Edicao.md` | Processo completo: planejamento, referências, edição, voz, avatar falante, cor e legendas |
| `skills/` | Skills do agente: edição, Google Flow, avatar falante, ElevenLabs, VoiceStudio e o catálogo Creator Studio |
| `ferramentas/elevenlabs/` | CLI de TTS e Voice Changer (ElevenLabs) |
| `ferramentas/voicestudio/` | Locução e Voice Changer locais (fallback), com testes |
| `ferramentas/google_flow/` | Cliente HTTP do `flow-mcp` (Google Flow) |
| `Material Bruto/`, `Projetos/`, `Exportações/`, `Referencias/` | Pastas do fluxo, vazias no repositório (ver o `README.md` de cada uma) |

## Requisitos

- Node.js 18 ou superior e Python 3.
- FFmpeg e ffprobe.
- Opcional, conforme o workflow: aplicativo VoiceStudio (fallback de voz local), `flow-mcp` (Google Flow), servidor MCP do Pexels, whisper.cpp para transcrição local, yt-dlp para referências.

## Configuração

```bash
# 1. Variáveis de ambiente (nunca versione o .env.local)
cp .env.example .env.local
# preencha ELEVENLABS_API_KEY, ELEVENLABS_VOICE_ID, VOICESTUDIO_PROFILE_ID etc.

# 2. Dependências de Node
npm install                 # raiz (SDK do ElevenLabs)
cd ferramentas && npm install && cd ..   # Remotion e HyperFrames

# 3. Conferir o conector de voz
node --env-file=.env.local ferramentas/elevenlabs/elevenlabs_cli.mjs quota
```

Modelo de transcrição local (opcional): baixe um modelo whisper.cpp compatível para `ferramentas/modelos/` (ex.: `ggml-base.bin`). Essa pasta não é versionada.

Servidor Pexels (opcional): o pacote `@CaullenOmdahl/pexels-mcp-server` não está incluído aqui; instale-o pelo cliente MCP com a sua `PEXELS_API_KEY`.

## Como usar

1. Crie `Projetos/<projeto>/` com um `conteudo/briefing.md`.
2. Coloque as fontes em `Material Bruto/<projeto>/`.
3. Peça ao agente a edição, lendo `AGENTS.md` e `Fluxo de Edicao.md`.
4. Entregas finais vão para `Exportações/<projeto>/`.

Testes do conector de locução (usam mock, sem gastar créditos nem exigir o VoiceStudio):

```bash
cd ferramentas/voicestudio && python3 -m unittest test_narrar.py && cd ../..
```

## Segurança e privacidade

- Chaves de API, IDs de voz e de perfil ficam apenas no `.env.local`.
- Mídia de origem, entregas e referências não são versionadas; o `.gitignore` bloqueia essas pastas.
- Os conectores de voz enviam o texto e os áudios aos serviços configurados. Use-os com autorização para esse envio e atenção aos custos.

## Créditos

- Processo inspirado em [video-use](https://github.com/browser-use/video-use).
- `skills/creator-studio*`: pacote de [SkillMedev/creator-studio](https://github.com/SkillMedev/creator-studio), licença MIT (ver `skills/creator-studio.LICENSE`).
- `skills/color-grade-ai/`: [isaacrowntree/color-grade-ai](https://github.com/isaacrowntree/color-grade-ai), licença MIT (ver `skills/color-grade-ai/LICENSE`).
- `skills/google-flow/`: baseada em `GTAI-1/flow-mcp`, `cmate0s/google-flow-skill` e `zysilm/video-producer-skill`.

Este repositório é distribuído sob a [licença MIT](LICENSE).
