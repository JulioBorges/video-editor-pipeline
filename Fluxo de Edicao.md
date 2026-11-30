# Fluxo de edição de vídeo

Esta adaptação foi inspirada em [video-use](https://github.com/browser-use/video-use), especialmente na sequência transcrição, decisões de corte, montagem, inspeção e revisão. É um guia de projeto; não pressupõe que os scripts originais ou ferramentas adicionais estejam instalados.

## Opções de criação de conteúdo com Creator Studio

Use as sete skills importadas como opções conforme o objetivo, consultando o [catálogo local](skills/creator-studio.md) para entregas, limites, origem e licença. Leia a skill escolhida antes de aplicá-la. Uma edição simples pode seguir diretamente para inventário e montagem; instalar o pacote não aprova as propostas que ele gerar.

| Etapa | Skill opcional | Como entra no processo |
|---|---|---|
| Planejamento | [creator-content-calendar](skills/creator-content-calendar/SKILL.md) | Definir pilares, frequência realista, ideias para 30 dias e revisão mensal a partir da disponibilidade e do histórico informado |
| Promessa, título e capa | [thumbnail-concept](skills/thumbnail-concept/SKILL.md) | Criar três conceitos e dois títulos por conceito; alinhar promessa e conteúdo antes de gravar, ou usar o vídeo real quando já gravado |
| Roteiro longo | [youtube-script-writer](skills/youtube-script-writer/SKILL.md) | Escrever abertura, blocos, conclusão e CTA com indicações de montagem; estimar tempos e depois recalcular com a voz real |
| Abertura de vídeo curto | [video-hook-writer](skills/video-hook-writer/SKILL.md) | Propor três ganchos com fala, primeiro quadro e texto; em recortes, preservar o sentido e a fala original |
| Descrição e capítulos | [show-notes-writer](skills/show-notes-writer/SKILL.md) | Usar a transcrição da montagem final para resumo, aprendizados, links e capítulos conferidos no vídeo |
| Desdobramentos | [content-repurposing](skills/content-repurposing/SKILL.md) | Selecionar momentos fortes do conteúdo real e propor cortes e textos para os canais utilizados; executar os recortes com as ferramentas locais |
| Aula ao vivo com oferta | [webinar-funnel-builder](skills/webinar-funnel-builder/SKILL.md) | Quando solicitado, planejar evento, oferta verdadeira, replay e comunicações; manter a execução externa separada do planejamento |

### Aplicação em um projeto

1. Registre em `Projetos/<projeto>/conteudo/briefing.md` objetivo, público, canal, formato, promessa, materiais disponíveis e opções selecionadas. Aproveite informações existentes; identifique hipóteses e resolva apenas lacunas que impeçam o trabalho.
2. Quando o pedido envolver planejamento ou roteiro novo, use calendário, conceitos de capa/título e roteiro conforme necessário. Salve `calendario.md`, `titulos-e-thumbnails.md`, `roteiro.md` e/ou `ganchos.md` nessa pasta. São rascunhos até aprovação quando exigida pelo pedido ou pelas regras de estilo. Não reescreva a fala de um vídeo existente por causa das fórmulas importadas.
3. Para locução sintetizada, converta o roteiro escolhido para o contrato de `Projetos/<projeto>/roteiro.json` descrito na integração VoiceStudio e use o manifesto de áudio com durações medidas. A skill de roteiro não substitui esse contrato nem a geração de voz.
4. Traduza as indicações de B-roll, gráficos e mudanças de ritmo para a lista de decisões de edição. Se houver proposta de novo estilo, passe antes pela ficha de revisão; siga então a edição, cor e legendas conforme o escopo solicitado.
5. Depois de estabilizar e inspecionar a montagem, gere, se incluídos no pedido, `descricao-e-capitulos.md` e `mapa-de-reaproveitamento.md` a partir da versão final. Registre o arquivo/versão usado e confira cada início/fim no vídeo. Se a montagem mudar, atualize os tempos. Gere recortes como versões separadas e revise imagem e som de cada entrega.
6. Guarde editáveis e planejamento em `Projetos`; coloque os arquivos finais e textos de entrega na subpasta do projeto em `Exportações`, confirmando o nome real no disco. No mapa de derivados, diferencie tempo no vídeo principal e tempo no recorte. Datas de distribuição são sugestões até haver autorização de execução.

Escreva em pt-BR, respeitando a voz do criador e o estilo aprovado. Não invente números, resultados nem depoimentos para fortalecer ganchos ou capas. Tempos, cadências, quantidade de derivados e benchmarks importados são referências ajustáveis; avalie o conteúdo e os dados reais. Essas skills são instruções de planejamento e escrita: não instalam ferramentas, não geram automaticamente imagens ou vídeos e não autorizam publicação, agendamento ou envio de mensagens. As skills externas citadas nos originais não estão incluídas; consulte o catálogo local para alternativas disponíveis.

## Referências e estilo

1. Salve cada referência em `Referencias`, identificando URL, título e data. Use yt-dlp quando disponível e adequado; não acesse conteúdos privados sem autorização ou contorne restrições de acesso. Preserve os arquivos baixados para uso futuro.
2. Inspecione amostras representativas do início, meio e fim, e de momentos importantes. Ouça trechos representativos. Use ffprobe, quadros de contato, forma de onda, detecção de silêncio e transcrição quando úteis. Verifique visualmente e auditivamente as conclusões; não afirme identificar uma fonte, música, efeito ou cor com certeza sem evidências.
3. Documente tipografia, cores, legendas, ritmo e duração dos planos, cortes, enquadramento, zoom, motion graphics, música, efeitos sonoros, narrativa e exemplos com timestamps. Diferencie observações de inferências.
4. Proponha uma ficha de estilo própria do projeto, distinguindo princípios aproveitados de elementos originais propostos. Apresente para revisão. Após aprovação explícita, salve a versão aprovada em `Referencias/Estilo-aprovado.md`, preservando o histórico e as referências. Aplique-a em edições futuras; alterações solicitadas prevalecem.

## Edição

1. Busque os vídeos de origem sempre na pasta `Material Bruto`, confirmando o nome real da pasta no sistema. Faça inventário das mídias e especificações, roteiro, formato, duração, destino e estilo aprovado. Resolva lacunas que impeçam a edição; caso contrário, adote escolhas razoáveis.
2. Transcreva com whisper.cpp quando disponível e mantenha cache por arquivo e versão do modelo. Marcas temporais são estimativas: revise bordas de palavras e cortes escutando o material. Preserve o sentido, evite cortes em palavras e mantenha pequenas folgas quando necessário.
3. Construa uma lista de cortes e cenas com timestamps, inserções, legendas, motion, trilha e créditos. Quando o usuário já solicitou a edição, avance; aprovação adicional só é necessária quando ele a exigir, como na ficha de estilo.
4. Use FFmpeg para processamento e montagem, Remotion para motion graphics em React e HyperFrames para animações HTML quando disponíveis. Prefira a ferramenta mais apropriada; não invente recursos instalados. Mantenha os projetos e parâmetros reproduzíveis.
5. Para Pexels, pesquise cenas pertinentes ao roteiro, registre URL, autor, licença e termos aplicáveis e baixe a qualidade adequada. Use o servidor MCP se estiver configurado; caso contrário, reporte a limitação e use alternativas disponíveis. Nunca imprima nem salve credenciais em arquivos do projeto.
6. Ajuste legendas à linha do tempo final e às áreas seguras; verifique contraste e sobreposição. Use transições e fades curtos quando apropriado para evitar cliques, sem aplicar valores fixos cegamente. Confira sincronização, legibilidade, enquadramento, volume e continuidade nas transições.
7. Exporte para `Exportações` em subpasta própria; inspecione o arquivo com ffprobe, amostre início, fim e pontos de corte, e escute passagens representativas. Corrija problemas antes da entrega. Informe resolução, duração, arquivos e eventuais limitações.

## Roteiro → voz (ElevenLabs ou VoiceStudio) → montagem

Para vídeos e seções de motion ou captura de tela narrados a partir de roteiro, consulte `skills/elevenlabs-voz/SKILL.md` e `ferramentas/elevenlabs/README.md`. Prepare blocos de fala com tags de emoção moderadas, velocidade natural (`1.05–1.12x`) e um plano visual em `Projetos/<projeto>/roteiro.json`.

Antes de sintetizar, confira a cota disponível no ElevenLabs (`node --env-file=.env.local ferramentas/elevenlabs/elevenlabs_cli.mjs quota`). Use a voz clonada definida em `ELEVENLABS_VOICE_ID` com o conector `ferramentas/elevenlabs/elevenlabs_cli.mjs tts`. Gere WAVs por cena (48 kHz mono 24-bit), preserve as respostas originais, concatene e salve o manifesto com durações reais em `Projetos/<projeto>/audio`. Use esses tempos como base para FFmpeg, Remotion ou HyperFrames, inserções Pexels e B-roll.

**Fallback de cota:** se o limite de caracteres do ElevenLabs acabar, mantenha exatamente o mesmo workflow trocando o motor para o **VoiceStudio** local (`skills/voicestudio-locucao/SKILL.md` e `ferramentas/voicestudio/narrar.py`, perfil definido em `VOICESTUDIO_PROFILE_ID`).

## Avatar falante: Google Flow (Omni Flash 1.2) → ElevenLabs Voice Changer → montagem

Consulte [a skill Avatar Falante](skills/avatar-falante/SKILL.md) e [a skill Google Flow](skills/google-flow/SKILL.md) quando o pedido envolver o apresentador falando em vídeo (cenas curtas de abertura e fechamento, respeitando a limitação de uso do Google Flow):

1. **Vídeo no Google Flow (`flow-mcp`):** confira sessão e créditos (`flow_status`). Gere o clipe usando o modelo **Omni Flash 1.2**, duração variável de **3 a 15 segundos**, sempre informando a **foto real de referência do apresentador como frame inicial** (`first_frame`, modo Frames). Se a fala passar de 15 segundos, divida em partes de 3 a 15 s nas pausas naturais, gere cada clipe, una os vídeos e salve-os em `Projetos/<projeto>/avatar/<versao>`.
2. **Voice Changer no ElevenLabs:** após unir as partes do vídeo, converta a voz para a voz clonada definida em `ELEVENLABS_VOICE_ID` (`eleven_multilingual_sts_v2`) com `ferramentas/elevenlabs/elevenlabs_cli.mjs voice-changer --remux-video`, preservando lip-sync, ritmo e vídeo original. Se o limite do ElevenLabs acabar, execute o mesmo passo com o Voice Changer local do **VoiceStudio** (`ferramentas/voicestudio/voice_changer.py`, endpoint `/convert` com `keep_delivery=true`, perfil definido em `VOICESTUDIO_PROFILE_ID`).

Revise identidade, boca/lip-sync, olhos, mãos, continuidade entre partes e áudio inteiro antes de concluir. Use os clipes finais e seus tempos medidos na montagem sem duplicar a fala embutida.

## Cor e legendas sob demanda

- **Correção e edição de cor:** quando solicitadas, consulte `skills/color-grade-ai/SKILL.md` e avalie planos representativos. Confira metadados e a interpretação de espaço de cor e transferência: as correções da ferramenta são para Rec.709 após eventual conversão apropriada de Log. Não presuma um LUT de conversão. Se for viável, gere LUT `.cube` e prévias em `Projetos` e compare antes/depois, incluindo tons de pele, altas luzes e consistência entre cenas. Aplique à cópia de trabalho, respeitando o pedido e o estilo aprovado, e registre versão, parâmetros e limitações.
- **Legendas:** quando solicitadas, transcreva localmente (whisper.cpp quando disponível) a partir da montagem já editada e gere SRT/ASS editável e uma versão final separada. Serviços externos de transcrição enviam mídia a terceiros: use-os somente com autorização para esse envio e para os custos aplicáveis, e não registre credenciais. Revise a transcrição em português e os tempos ouvindo o áudio, mantendo fidelidade à fala; não remova vícios de linguagem nem reformule frases automaticamente. Verifique margens, contraste, tamanho e sincronização em amostras do vídeo exportado.
- Antes de utilizar qualquer skill ou ferramenta, leia suas instruções e verifique suas dependências e capacidade real. Se não estiverem disponíveis, explique e use alternativa adequada quando possível. A presença de um repositório não comprova que todos os recursos estejam instalados ou testados.

## Ferramentas esperadas

- FFmpeg/ffprobe: análise, conversão e montagem.
- yt-dlp: obtenção das referências autorizadas.
- whisper.cpp e modelo compatível: transcrição local.
- Remotion e HyperFrames: motion graphics e renderização (dependências em `ferramentas/package.json`).
- Pexels MCP: pesquisa e metadados de mídia, mediante chave e configuração do cliente MCP.
- `skills/color-grade-ai`: análise de cor e geração de LUTs; Ruby, Python e bibliotecas conforme o recurso.

Antes de cada uso, verifique se a ferramenta realmente está acessível. Se faltar, informe; não declare instalação ou testes concluídos sem verificação funcional.

## Ambiente local

As dependências de motion são instaladas com `npm install` dentro de `ferramentas/`, e ficam em `ferramentas/node_modules/.bin`. Se for usar transcrição local, baixe um modelo whisper.cpp compatível (por exemplo, `ggml-base.bin`) para `ferramentas/modelos/`. O modelo base é multilíngue e pode precisar de revisão ou substituição por um modelo mais preciso. O servidor Pexels é um pacote externo (`@CaullenOmdahl/pexels-mcp-server`, publicado no Smithery, não incluído neste repositório); requer chave Pexels em `PEXELS_API_KEY` e configuração no cliente MCP. Nunca inclua chaves nos arquivos do projeto.
