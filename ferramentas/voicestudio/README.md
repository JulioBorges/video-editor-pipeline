# VoiceStudio no pipeline local

Contrato verificado no aplicativo instalado: VoiceStudio API `0.5.7`, `http://127.0.0.1:3900/openapi.json`. Código de referência: `/Applications/VoiceStudio.app/Contents/Resources/backend/api/routers/openai_compat.py` e `omnivoice/utils/voice_design.py`. Revalidar depois de atualizações. Não depende de uma API OpenAI externa, chave ou pacote Python adicional.

Com o VoiceStudio aberto, execute na raiz do projeto:

```bash
python3 ferramentas/voicestudio/narrar.py status
python3 ferramentas/voicestudio/narrar.py profiles
python3 ferramentas/voicestudio/narrar.py generate ferramentas/voicestudio/roteiro.exemplo.json --out Projetos/meu-video/audio --dry-run
python3 ferramentas/voicestudio/narrar.py generate ferramentas/voicestudio/roteiro.exemplo.json --out Projetos/meu-video/audio
```

Copie e adapte o exemplo em `Projetos/<projeto>/roteiro.json`. `profile_id` deve identificar um perfil clonado salvo no seu VoiceStudio (liste-os com `profiles`); no roteiro de exemplo, substitua `SEU_PROFILE_ID` pelo ID do seu perfil. A validação a seco confere o roteiro sem gerar áudio; a geração verifica o perfil na API. Dependências: Python 3, FFmpeg e ffprobe. Pelo menos um GiB livre é exigido antes de gerar; reserve espaço adicional para a montagem do vídeo.

`--base-url http://127.0.0.1:PORTA` deve vir antes do subcomando quando a porta mudar. Apenas loopback HTTP é aceito. `--timeout 600` define o limite por requisição. O script não instala, não inicia serviço permanente e não altera configurações do aplicativo.

O JSON define `profile_id`, `language` (padrão `pt`), `speed`, `seed`, `fps`, `trim_edges` e `scenes`. Cada cena tem `id` único, `text` e `visual` opcional. O conector envia `model=omnivoice`, `voice=<profile_id>`, `input=<text>`, idioma, velocidade, seed e `response_format=wav` para `POST /v1/audio/speech`. A seed é registrada para repetibilidade, sem promessa de determinismo absoluto entre versões/hardware. Não há inferência de estilo emocional pelo campo `visual`.

Saídas em `Projetos/<projeto>/audio`:

- `<id>.original.wav`: resposta preservada da API.
- `<id>.wav`: áudio compatibilizado em 48 kHz, mono, PCM 24 bits. `trim_edges=false` por padrão; quando ativado, processa somente as pontas e conserva folga de oitenta milissegundos.
- `narracao.wav`: concatenação sequencial, sem sobreposição, música ou silêncios artificiais adicionais.
- `entrada.json`: roteiro/configuração imutáveis para aquela pasta.
- `manifesto.json`: arquivos, hashes, durações reais, tempos acumulados, frames e instruções visuais. `duration_warning=true` indica cena fora da faixa editorial de cinco a dez segundos. Não implica erro de síntese.

Repetir o mesmo comando reaproveita cenas concluídas com SHA-256 válido. Se áudio concluído estiver alterado/ausente, ou a configuração mudar, use uma nova pasta para preservar a versão anterior. Uma falha após obter o WAV original permite retomar o processamento local. Falha HTTP, timeout ou interrupção antes de salvar o original deixa `<id>.pendente.json`; não há retry automático de síntese incerta. Confira o aplicativo e, se quiser repetir a geração, remova apenas esse marcador do projeto. Não rode dois processos na mesma pasta.

O manifesto conecta a locução à montagem existente em FFmpeg, Remotion ou HyperFrames. Frames são arredondados nos limites acumulados para evitar deriva por arredondamento de cada cena; o áudio continua sendo o relógio principal. `visual.type`, `visual.brief` e `visual.pexels_query` são metadados editoriais, não execução de buscas ou render. B-roll pode ocupar toda a cena ou dividir esse intervalo em planos menores. Créditos e licença ficam no projeto.

O áudio fica marcado como `pending_listening` até revisão humana/editorial. Nenhum vídeo é renderizado por este conector. Fontes em `Material Bruto`, referências e arquivos publicados permanecem preservados.
