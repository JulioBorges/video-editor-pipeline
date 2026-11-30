---
name: voicestudio-locucao
description: Preparar roteiros de locução em português e gerar áudio pela API local do VoiceStudio com a voz clonada do projeto (perfil em VOICESTUDIO_PROFILE_ID), entregando WAVs por cena e tempos para montagem.
---

# Locução com VoiceStudio

Leia `AGENTS.md` e `Fluxo de Edicao.md` do projeto. Esta skill cobre escrita e áudio. Para comandos, contrato JSON e comportamento em falhas da locução, consulte [a integração local](../../ferramentas/voicestudio/README.md).

## Escrever para falar

Preserve fatos, sentido e voz autoral do roteiro. Use frases naturais em português brasileiro, uma ideia por bloco e pausas em lugares que permitam respiração. Mantenha texto de exibição separado do texto enviado ao TTS: escreva números, datas, moedas e porcentagens por extenso na locução; expanda siglas ou registre pronúncias quando necessário. Adapte termos estrangeiros apenas se a pronúncia estiver errada; mantenha nomes e grafias corretas nos elementos visuais. Não envie marcações de cena, descrições visuais ou instruções de atuação dentro da fala.

Como ponto de partida, use blocos de doze a vinte e cinco palavras, visando cinco a dez segundos. Ajuste após sintetizar e medir; isso é uma convenção editorial, não uma duração garantida. Blocos maiores são permitidos quando o sentido e o vídeo pedirem. Prefira reescrever ou dividir a cena a acelerar artificialmente para caber.

Vírgulas, pontos e reticências influenciam a prosódia, sem garantir pausas de duração fixa. Use exclamações com moderação para energia; não prometa abertura de boca ou expressão facial específicas. Lip-sync depende do modelo de vídeo e do áudio real.

Comece em `1.00x`; experimente `0.90–0.95x` para cadência deliberada e `1.05–1.15x` para energia. São pontos de partida a ouvir, não presets de qualidade garantida.

## Clonagem e design

O padrão é **Voice Cloning**, preservando a identidade do perfil clonado configurado em `VOICESTUDIO_PROFILE_ID`. Verifique `profiles` e use o ID exato. Confira novamente em cada ambiente. Não troque por voz padrão nem recrie ou altere o perfil automaticamente.

Na clonagem, a referência salva define a voz. Não envie descritores de gênero, idade ou timbre para tentar redesenhá-la. Se for necessário criar uma nova referência, use material limpo de `Material Bruto`, sem música, reverberação ou outras vozes, com transcrição fiel. Um trecho de cinco a oito segundos pode ser experimentado; duração ideal e emoção devem ser avaliadas no motor real. Preserve o original.

**Compatibilidade verificada:** VoiceStudio `0.5.7`, motor `omnivoice`. O código instalado em `omnivoice/utils/voice_design.py` define um vocabulário fechado. A rota compatível aceita `instructions`, mas filtra prosa livre; `instruct` explícito pode rejeitar tags desconhecidas. Portanto, frases como `warm baritone, calm documentary narrator, clean studio recording` são direção criativa, não parâmetros comprovadamente aceitos.

Somente se o pedido for Voice Design: use tags verificadas, por exemplo `male, middle-aged, low pitch`. Há categorias de gênero, idade, pitch, whisper e sotaques; reconsulte o motor instalado antes de usar. Não assuma que `portuguese accent` equivale a português brasileiro. Um briefing em inglês com gênero/idade, timbre, cadência, intenção e acústica pode acompanhar a direção artística, explicitamente separado do campo técnico aceito. O conector deste projeto usa perfis clonados; design exige uma etapa própria no aplicativo.

## Gerar e preparar a montagem

Produza um JSON no contrato de `ferramentas/voicestudio/roteiro.exemplo.json`, com `text` falado e `visual` para motion, animação, Pexels ou B-roll. Salve o roteiro por projeto e chame o conector. Confira o espaço livre; o aplicativo deve estar aberto e o motor disponível. O conector mantém a API em loopback e gera cenas sequencialmente.

Guarde o WAV original por cena, o WAV normalizado para 48 kHz mono PCM 24 bits, a narração concatenada e o manifesto em `Projetos/<projeto>/audio`. `trim_edges` é opcional e desligado por padrão: quando usado, inspecione as bordas para não cortar consoantes nem respirações. Não remova pausas internas indiscriminadamente.

Monte imagens e animações a partir de `start_seconds`, `end_seconds`, `start_frame` e `duration_frames` do manifesto. Os tempos vêm do WAV processado. Legendas palavra a palavra precisam de transcrição ou alinhamento separado e revisão. `visual` é um plano editorial: não comprova download, licença ou render. Use as ferramentas existentes, respeite o estilo aprovado, registre créditos das mídias e entregue os vídeos em `Exportações` (confirme a grafia real no disco).

Para vídeos com apresentador, o fluxo padrão converte a voz do vídeo gerado pelo Google Flow (ver `skills/avatar-falante/SKILL.md`); os WAVs desta skill servem às narrações de motions e telas.

Ouça início, fim, palavras estrangeiras e emendas; revise pronúncia, identidade vocal, respiração, artefatos, cliques e volume. Transcrição e análise de sinal são verificações auxiliares. Se não houver escuta possível, declare a limitação e deixe `review_status` pendente. Nunca chame áudio ou vídeo de final apenas por passar no ffprobe.

## Resposta ao preparar um áudio ou cena

Use estas três seções para o pacote de locução. Em tarefas de integração, diagnóstico ou implementação, responda normalmente com resultado e limitações.

### 1. Configuração no VoiceStudio
- **Idioma:** Português (`pt` na API)
- **Velocidade (Speed):** valor escolhido
- **Estilo:** Voice Cloning ou Voice Design; indicar o perfil quando aplicável

### 2. Voice Design Prompt (copiar e colar)

Para clonagem, informe `Não se aplica — usar o perfil clonado do projeto` e não invente um prompt técnico. Para design, forneça em bloco `text` apenas tags aceitas na instalação; explique separadamente qualquer direção artística sem suporte comprovado.

### 3. Roteiro por bloco de cena (pronto para montagem)
- **Cena 1 (~Xs):** "Texto falado."
- **Cena 2 (~Xs):** "Texto falado."

Identifique tempos estimados antes da síntese e tempos medidos depois. Quando gerar arquivos, acrescente os links e o estado de revisão nesta última seção.
