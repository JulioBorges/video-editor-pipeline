---
name: video-editor
description: Editar vídeos do projeto, estudar referências, propor e aplicar estilo aprovado, criar motion graphics e selecionar imagens de apoio.
---

# Editor de vídeo

Adaptação do processo de [video-use](https://github.com/browser-use/video-use) para as ferramentas e pastas deste projeto. Leia `AGENTS.md` e `Fluxo de Edicao.md` na raiz antes de começar. Esta versão descreve um fluxo próprio e não presume que os scripts auxiliares do video-use original estejam instalados.

Para referências, baixe os links autorizados, analise trechos visuais e sonoros, registre evidências e apresente uma ficha de estilo original para aprovação. Só registre e reutilize o estilo como aprovado após confirmação do criador.

Para editar, inventarie material e roteiro, consulte o estilo aprovado, transcreva quando necessário, planeje cortes e inserções, produza motion e selecione imagens de apoio adequadas. Use FFmpeg, whisper.cpp, yt-dlp, Remotion, HyperFrames e Pexels quando estiverem disponíveis. Trabalhe com cópias e mantenha um projeto reproduzível. Não presuma a existência de credenciais ou serviços.

Quando o criador solicitar correção ou edição de cores, consulte `skills/color-grade-ai/SKILL.md` e use suas ferramentas se adequadas e disponíveis. Analise amostras representativas, confira a transferência e o espaço de cor antes de aplicar LUTs e registre parâmetros e artefatos. Preserve a intenção visual e o estilo aprovado; compare imagens antes e depois.

Quando o criador solicitar legendas, transcreva localmente (whisper.cpp quando disponível) e adapte o resultado à linha do tempo final. Serviços externos de transcrição enviam mídia a terceiros e exigem autorização e chave; use-os somente com essa autorização. Use caminhos locais do projeto. Revise texto e tempos contra o áudio; não reescreva a fala nem remova palavras automaticamente. Mantenha arquivos editáveis e verifique legibilidade, áreas seguras e sincronização.

Revise a sincronização, os cortes, o som, as legendas e o enquadramento do resultado final. Verifique metadados e trechos relevantes do vídeo exportado, corrija falhas e comunique limitações reais.

## Práticas adaptadas de video-use

Quando o projeto partir de roteiro para narração de motions e telas com a voz clonada do criador, consulte `skills/elevenlabs-voz/SKILL.md` e gere cenas pela API **ElevenLabs** (`ferramentas/elevenlabs/elevenlabs_cli.mjs`, voz definida em `ELEVENLABS_VOICE_ID`, com tags de emoção e velocidade natural), checando antes a cota. Se o limite do ElevenLabs acabar, use o mesmo workflow no **VoiceStudio** local (`skills/voicestudio-locucao/SKILL.md`, `ferramentas/voicestudio/narrar.py`). Para avatar falante (cenas curtas de abertura e fechamento), consulte `skills/avatar-falante/SKILL.md` e `skills/google-flow/SKILL.md`: o fluxo gera vídeos de **3 a 15 segundos** no **Google Flow** (modelo Omni Flash 1.2, foto de referência como frame inicial, dividindo e unindo se passar de 15 s) e aplica conversão de voz com o **ElevenLabs Voice Changer**, com fallback VoiceStudio `/convert`.

Use a fala e as pausas para orientar os cortes quando o material for falado; confira imagens nos pontos de decisão. Guarde transcrição por fonte e modelo, lista de decisões de edição, projeto, legendas, mídias licenciadas e verificações em uma pasta própria do projeto. Não dependa dos auxiliares nem de serviços pagos do repositório original. Recalcule tempos das legendas na linha do tempo de saída e aplique-as após as sobreposições. Ajuste timestamps das animações à janela em que aparecem e confira o áudio nas emendas. Marcas de transcrição não substituem revisão auditiva. Escolha o método de concatenação e a codificação conforme os codecs e a montagem, verificando a saída; não suponha que concatenação sem recodificação seja sempre possível. O pedido de edição autoriza executá-la; a ficha de estilo exige aprovação explícita.

## Opções editoriais do Creator Studio

Para planejar conteúdo, roteiro, abertura, capa/título, descrição, reaproveitamento ou webinar, consulte o [catálogo do pacote](../creator-studio.md) e a seção correspondente de `Fluxo de Edicao.md`. Leia apenas as skills pertinentes ao pedido antes de aplicá-las:

- `skills/creator-content-calendar/SKILL.md`: pilares, cadência e banco de pautas.
- `skills/youtube-script-writer/SKILL.md`: roteiro longo com blocos e indicações de edição.
- `skills/video-hook-writer/SKILL.md`: variantes de fala e primeiro quadro para vídeos curtos.
- `skills/thumbnail-concept/SKILL.md`: conceitos de thumbnail e títulos complementares.
- `skills/show-notes-writer/SKILL.md`: descrição, aprendizados e capítulos da montagem final.
- `skills/content-repurposing/SKILL.md`: mapa de cortes e textos derivados do conteúdo real.
- `skills/webinar-funnel-builder/SKILL.md`: planejamento de aula ao vivo com oferta, quando solicitado.

São opções, sem obrigação de executar o pacote inteiro. Produza em pt-BR, preserve a fala original de vídeos existentes e identifique hipóteses. Os originais do pacote estão preservados; regras locais e instruções do criador prevalecem. Confira timestamps contra a exportação final e adapte estimativas à voz medida. Mantenha decisões e rascunhos em `Projetos/<projeto>/conteudo/`. Conceitos de capa precisam de produção visual; mapas de derivados precisam de montagem e inspeção. Não presuma que as outras skills citadas nos originais estejam instaladas. Propostas não equivalem a estilo aprovado nem autorizam publicação ou envio de mensagens.
