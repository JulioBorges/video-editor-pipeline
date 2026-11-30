#!/usr/bin/env node
/**
 * Conector ElevenLabs para o pipeline de edição de vídeos.
 *
 * Carregue a chave com:
 *   node --env-file=.env.local ferramentas/elevenlabs/elevenlabs_cli.mjs <comando> [opções]
 *
 * Comandos:
 *   quota
 *   voices
 *   tts <roteiro.json> --out <pasta> [--voice-id ID] [--model-id MODEL] [--dry-run]
 *   voice-changer --input <arquivo> [--input <arquivo2> ...] --out <saida.wav>
 *                 [--remux-video <video_final.mp4>] [--voice-id ID]
 *                 [--model-id eleven_multilingual_sts_v2] [--no-denoise] [--seed N] [--dry-run]
 */

import { ElevenLabsClient } from "@elevenlabs/elevenlabs-js";
import { createHash } from "node:crypto";
import { createReadStream, createWriteStream, existsSync, mkdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { extname, join, resolve } from "node:path";
import { spawnSync } from "node:child_process";
import { Readable } from "node:stream";
import { pipeline } from "node:stream/promises";

export const DEFAULT_VOICE_ID = process.env.ELEVENLABS_VOICE_ID ?? "";

function requireVoiceId() {
  if (!DEFAULT_VOICE_ID) die("Defina ELEVENLABS_VOICE_ID no .env.local ou informe --voice-id.");
  return DEFAULT_VOICE_ID;
}
export const DEFAULT_TTS_MODEL = "eleven_v4";
export const DEFAULT_STS_MODEL = "eleven_multilingual_sts_v2";
export const DEFAULT_OUTPUT_FORMAT = "mp3_44100_128";

function die(msg, code = 1) {
  console.error(`Erro: ${msg}`);
  process.exit(code);
}

function runBin(bin, args) {
  const res = spawnSync(bin, args, { encoding: "utf8" });
  if (res.status !== 0) {
    throw new Error(`${bin} falhou (${res.status}): ${(res.stderr || res.stdout || "").trim()}`);
  }
  return (res.stdout || "").trim();
}

function ffprobeDuration(filePath) {
  const out = runBin("ffprobe", [
    "-v", "error",
    "-show_entries", "format=duration",
    "-of", "csv=p=0",
    filePath,
  ]);
  return Number(out);
}

function sha256File(filePath) {
  return createHash("sha256").update(readFileSync(filePath)).digest("hex");
}

function isQuotaError(err) {
  const status = err?.statusCode ?? err?.status;
  const msg = String(err?.message || err?.body || err || "").toLowerCase();
  return status === 402 || status === 429 || msg.includes("quota") || msg.includes("credit") || msg.includes("character limit") || msg.includes("payment_issue") || msg.includes("payment_required");
}

function getClient() {
  if (!process.env.ELEVENLABS_API_KEY) {
    die("ELEVENLABS_API_KEY não definida. Execute com `node --env-file=.env.local ...`.");
  }
  return new ElevenLabsClient();
}

async function writeWebStream(webStream, destPath) {
  const nodeStream = typeof webStream?.getReader === "function"
    ? Readable.fromWeb(webStream)
    : webStream;
  await pipeline(nodeStream, createWriteStream(destPath));
}

function parseArgs(argv) {
  const pos = [];
  const opts = {};
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a.startsWith("--")) {
      const key = a.slice(2);
      const next = argv[i + 1];
      if (!next || next.startsWith("--")) {
        opts[key] = true;
      } else {
        if (key === "input") {
          opts.inputs = opts.inputs || [];
          opts.inputs.push(next);
        } else {
          opts[key] = next;
        }
        i++;
      }
    } else {
      pos.push(a);
    }
  }
  return { pos, opts };
}

function buildVoiceSettings(modelId, cfg) {
  const isV4 = /^eleven_v4/i.test(modelId);
  const settings = {
    stability: cfg.stability ?? 0.45,
    similarityBoost: cfg.similarity_boost ?? 0.78,
  };
  if (!isV4) {
    if (cfg.style !== undefined) settings.style = cfg.style;
    if (cfg.speed !== undefined) settings.speed = cfg.speed;
    if (cfg.use_speaker_boost !== undefined) settings.useSpeakerBoost = cfg.use_speaker_boost;
  }
  return settings;
}

async function cmdQuota() {
  const client = getClient();
  const sub = await client.user.subscription.get();
  const used = sub.characterCount ?? sub.character_count ?? 0;
  const limit = sub.characterLimit ?? sub.character_limit ?? 0;
  const remaining = Math.max(0, limit - used);
  console.log(JSON.stringify({
    tier: sub.tier,
    status: sub.status,
    character_count: used,
    character_limit: limit,
    character_remaining: remaining,
    next_reset_unix: sub.nextCharacterCountResetUnix ?? sub.next_character_count_reset_unix ?? null,
    fallback_recommended: remaining < 500,
  }, null, 2));
}

async function cmdVoices() {
  const client = getClient();
  const res = await client.voices.getAll();
  const voices = (res.voices || []).map((v) => ({
    voice_id: v.voiceId ?? v.voice_id,
    name: v.name,
    category: v.category,
    is_default_voice: (v.voiceId ?? v.voice_id) === DEFAULT_VOICE_ID,
  }));
  console.log(JSON.stringify({
    default_voice_id: DEFAULT_VOICE_ID,
    default_found: voices.some((v) => v.is_default_voice),
    count: voices.length,
    voices,
  }, null, 2));
}

async function cmdTts(scriptPath, opts) {
  if (!scriptPath) die("Informe o caminho do roteiro.json.");
  if (!opts.out) die("Informe --out <pasta>.");

  const script = JSON.parse(readFileSync(resolve(scriptPath), "utf8"));
  const outDir = resolve(opts.out);
  const fps = Number(script.fps || 30);
  const voiceId = opts["voice-id"] || script.voice_id || requireVoiceId();
  const modelId = opts["model-id"] || script.model_id || DEFAULT_TTS_MODEL;
  const languageCode = script.language || "pt";
  const outputFormat = opts["output-format"] || script.output_format || DEFAULT_OUTPUT_FORMAT;
  const baseSpeed = script.speed ?? 1.08;
  const baseStability = script.stability ?? 0.45;
  const baseSimilarity = script.similarity_boost ?? 0.78;
  const baseStyle = script.style ?? 0.15;
  const baseSeed = script.seed;

  const scenes = script.scenes || [];
  if (!scenes.length) die("roteiro.json sem cenas.");

  const totalChars = scenes.reduce((acc, s) => acc + String(s.text || "").length, 0);

  if (opts["dry-run"]) {
    console.log(JSON.stringify({
      status: "validated_dry_run",
      engine: "elevenlabs_tts",
      voice_id: voiceId,
      model_id: modelId,
      language_code: languageCode,
      default_speed: baseSpeed,
      scene_count: scenes.length,
      estimated_characters: totalChars,
      out_dir: outDir,
    }, null, 2));
    return;
  }

  mkdirSync(outDir, { recursive: true });
  const client = getClient();

  // Confere saldo antes de sintetizar para evitar gasto parcial sem aviso
  try {
    const sub = await client.user.subscription.get();
    const used = sub.characterCount ?? sub.character_count ?? 0;
    const limit = sub.characterLimit ?? sub.character_limit ?? 0;
    const remaining = Math.max(0, limit - used);
    if (limit > 0 && remaining < totalChars) {
      die(
        `Limite insuficiente no ElevenLabs (restam ${remaining} caracteres; roteiro exige ~${totalChars}). ` +
        `Acione o fallback com VoiceStudio (ferramentas/voicestudio/narrar.py).`,
        2,
      );
    }
  } catch (err) {
    console.error(`Aviso: não foi possível consultar cota previamente (${err.message}). Prosseguindo...`);
  }

  const manifestScenes = [];
  let cursor = 0;
  const wavFiles = [];

  for (const scene of scenes) {
    const id = scene.id;
    const text = String(scene.text || "").trim();
    if (!id || !text) die(`Cena inválida no roteiro: ${JSON.stringify(scene)}`);

    const sceneModel = scene.model_id || modelId;
    const sceneSpeed = scene.speed ?? baseSpeed;
    const sceneVoiceId = scene.voice_id || voiceId;
    const isV4 = /^eleven_v4/i.test(sceneModel);
    const isV2 = sceneModel === "eleven_multilingual_v2";

    const voiceSettings = buildVoiceSettings(sceneModel, {
      stability: scene.stability ?? baseStability,
      similarity_boost: scene.similarity_boost ?? baseSimilarity,
      style: scene.style ?? baseStyle,
      speed: sceneSpeed,
      use_speaker_boost: scene.use_speaker_boost ?? true,
    });

    const req = {
      text,
      modelId: sceneModel,
      outputFormat,
      voiceSettings,
    };
    if (!isV2 && languageCode) req.languageCode = languageCode;
    if (scene.seed ?? baseSeed) req.seed = Number(scene.seed ?? baseSeed);

    console.log(`Gerando ${id} (${sceneModel}, speed=${sceneSpeed})...`);
    const origExt = outputFormat.startsWith("mp3") ? ".mp3" : ".bin";
    const origPath = join(outDir, `${id}.original${origExt}`);
    const wavPath = join(outDir, `${id}.wav`);

    try {
      const audioStream = await client.textToSpeech.convert(sceneVoiceId, req);
      await writeWebStream(audioStream, origPath);
    } catch (err) {
      if (isQuotaError(err)) {
        die(
          `Limite do ElevenLabs atingido na cena '${id}'. Use o fallback com VoiceStudio (ferramentas/voicestudio/narrar.py). Detalhe: ${err.message}`,
          2,
        );
      }
      throw err;
    }

    // Normaliza para 48kHz mono PCM 24-bit; se modelo for eleven_v4 e speed != 1.0, aplica atempo limpo
    const af = [];
    if (isV4 && Math.abs(sceneSpeed - 1.0) > 0.01) {
      af.push(`atempo=${sceneSpeed}`);
    }
    const ffArgs = ["-y", "-loglevel", "error", "-i", origPath];
    if (af.length) ffArgs.push("-af", af.join(","));
    ffArgs.push("-ar", "48000", "-ac", "1", "-c:a", "pcm_s24le", wavPath);
    runBin("ffmpeg", ffArgs);

    const dur = ffprobeDuration(wavPath);
    const startFrame = Math.round(cursor * fps);
    const endSec = cursor + dur;
    const endFrame = Math.round(endSec * fps);

    manifestScenes.push({
      id,
      text,
      audio: `${id}.wav`,
      original: `${id}.original${origExt}`,
      engine: "elevenlabs_tts",
      voice_id: sceneVoiceId,
      model_id: sceneModel,
      speed: sceneSpeed,
      duration_seconds: dur,
      sha256: sha256File(wavPath),
      visual: scene.visual || null,
      start_seconds: cursor,
      end_seconds: endSec,
      start_frame: startFrame,
      duration_frames: endFrame - startFrame,
    });
    cursor = endSec;
    wavFiles.push(wavPath);
  }

  // Concatena narração completa
  const concatList = join(outDir, "concat.txt");
  writeFileSync(concatList, wavFiles.map((f) => `file '${f.replace(/'/g, "'\\''")}'`).join("\n") + "\n");
  const narracaoPath = join(outDir, "narracao.wav");
  runBin("ffmpeg", [
    "-y", "-loglevel", "error",
    "-f", "concat", "-safe", "0", "-i", concatList,
    "-ar", "48000", "-ac", "1", "-c:a", "pcm_s24le",
    narracaoPath,
  ]);

  const manifesto = {
    schema_version: 2,
    engine: "elevenlabs_tts",
    voice_id: voiceId,
    model_id: modelId,
    review_status: "pending_listening",
    fps,
    duration_seconds: cursor,
    duration_frames: Math.round(cursor * fps),
    audio: "narracao.wav",
    scenes: manifestScenes,
  };
  writeFileSync(join(outDir, "manifesto.json"), JSON.stringify(manifesto, null, 2));
  console.log(`Gerado: ${narracaoPath} (${cursor.toFixed(2)}s). Revisão auditiva pendente.`);
}

async function cmdVoiceChanger(opts) {
  const inputs = (opts.inputs || []).map((p) => resolve(p));
  if (!inputs.length) die("Informe ao menos um --input <video_ou_audio>.");
  if (!opts.out) die("Informe --out <saida.wav>.");

  for (const p of inputs) {
    if (!existsSync(p)) die(`Arquivo não encontrado: ${p}`);
  }

  const outWav = resolve(opts.out);
  const outDir = resolve(outWav, "..");
  const voiceId = opts["voice-id"] || requireVoiceId();
  const modelId = opts["model-id"] || DEFAULT_STS_MODEL;
  const removeBackgroundNoise = !opts["no-denoise"];
  const outputFormat = opts["output-format"] || DEFAULT_OUTPUT_FORMAT;
  const remuxVideo = opts["remux-video"] ? resolve(opts["remux-video"]) : null;
  const videoExts = new Set([".mp4", ".mov", ".mkv", ".webm"]);
  const isVideo = videoExts.has(extname(inputs[0]).toLowerCase());

  if (opts["dry-run"]) {
    console.log(JSON.stringify({
      status: "validated_dry_run",
      engine: "elevenlabs_voice_changer",
      inputs,
      is_video: isVideo,
      will_join_clips: inputs.length > 1,
      voice_id: voiceId,
      model_id: modelId,
      remove_background_noise: removeBackgroundNoise,
      out_wav: outWav,
      remux_video: remuxVideo,
    }, null, 2));
    return;
  }

  mkdirSync(outDir, { recursive: true });

  // 1. Se houver múltiplos clipes do Google Flow (<=15s cada), une primeiro
  let workingMedia = inputs[0];
  if (inputs.length > 1) {
    const joinedPath = join(outDir, isVideo ? "flow-unido.mp4" : "audio-unido.wav");
    if (isVideo) {
      const ffArgs = ["-y", "-loglevel", "error"];
      for (const f of inputs) ffArgs.push("-i", f);
      const filterParts = [];
      const concatIn = [];
      for (let i = 0; i < inputs.length; i++) {
        filterParts.push(`[${i}:v]setpts=PTS-STARTPTS,fps=30,format=yuv420p[v${i}]`);
        filterParts.push(`[${i}:a]asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=mono[a${i}]`);
        concatIn.push(`[v${i}][a${i}]`);
      }
      filterParts.push(`${concatIn.join("")}concat=n=${inputs.length}:v=1:a=1[vc][ac]`);
      ffArgs.push(
        "-filter_complex", filterParts.join(";"),
        "-map", "[vc]", "-map", "[ac]",
        "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-r", "30",
        "-c:a", "aac", "-ar", "48000", "-ac", "1", "-b:a", "192k",
        joinedPath,
      );
      runBin("ffmpeg", ffArgs);
    } else {
      const listFile = join(outDir, "sts-concat.txt");
      writeFileSync(listFile, inputs.map((f) => `file '${f.replace(/'/g, "'\\''")}'`).join("\n") + "\n");
      runBin("ffmpeg", [
        "-y", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", listFile,
        "-ar", "48000", "-ac", "1", "-c:a", "pcm_s24le",
        joinedPath,
      ]);
    }
    workingMedia = joinedPath;
  }

  // 2. Extrai áudio fonte limpo (MP3 192k para ficar bem abaixo de 50 MB)
  const sourceAudio = join(outDir, "sts-source.mp3");
  runBin("ffmpeg", [
    "-y", "-loglevel", "error",
    "-i", workingMedia,
    "-vn", "-ar", "44100", "-ac", "1", "-b:a", "192k",
    sourceAudio,
  ]);

  const dur = ffprobeDuration(sourceAudio);
  if (dur > 295) {
    die(`Áudio de entrada tem ${dur.toFixed(1)}s (limite do Voice Changer é 5 min / 300s). Divida o vídeo antes.`);
  }
  const sizeMb = statSync(sourceAudio).size / (1024 * 1024);
  if (sizeMb > 49) {
    die(`Áudio de entrada tem ${sizeMb.toFixed(1)} MB (limite do Voice Changer é 50 MB).`);
  }

  // 3. Converte voz com ElevenLabs Speech-to-Speech
  const client = getClient();
  const convertedRaw = join(outDir, "sts-converted.mp3");
  const req = {
    audio: createReadStream(sourceAudio),
    modelId,
    outputFormat,
    removeBackgroundNoise,
    voiceSettings: JSON.stringify({
      stability: Number(opts.stability ?? 0.5),
      similarity_boost: Number(opts["similarity-boost"] ?? 0.8),
      style: Number(opts.style ?? 0.1),
      use_speaker_boost: true,
    }),
  };
  if (opts.seed) req.seed = Number(opts.seed);

  console.log(`Convertendo voz via ElevenLabs Voice Changer (voice=${voiceId}, model=${modelId}, ${dur.toFixed(2)}s)...`);
  try {
    const audioStream = await client.speechToSpeech.convert(voiceId, req);
    await writeWebStream(audioStream, convertedRaw);
  } catch (err) {
    if (isQuotaError(err)) {
      die(
        `Limite do ElevenLabs atingido no Voice Changer. Acione o fallback no VoiceStudio (Voice Changer local). Detalhe: ${err.message}`,
        2,
      );
    }
    throw err;
  }

  // 4. Normaliza saída para WAV 48kHz mono PCM 24-bit
  runBin("ffmpeg", [
    "-y", "-loglevel", "error",
    "-i", convertedRaw,
    "-ar", "48000", "-ac", "1", "-c:a", "pcm_s24le",
    outWav,
  ]);

  const outDur = ffprobeDuration(outWav);
  const result = {
    engine: "elevenlabs_voice_changer",
    voice_id: voiceId,
    model_id: modelId,
    source_media: workingMedia,
    source_duration_seconds: dur,
    output_wav: outWav,
    output_duration_seconds: outDur,
    review_status: "pending_audiovisual_review",
  };

  // 5. Remuxa no vídeo final se solicitado
  if (remuxVideo && isVideo) {
    mkdirSync(resolve(remuxVideo, ".."), { recursive: true });
    runBin("ffmpeg", [
      "-y", "-loglevel", "error",
      "-i", workingMedia,
      "-i", outWav,
      "-map", "0:v:0", "-map", "1:a:0",
      "-c:v", "copy",
      "-c:a", "aac", "-ar", "48000", "-ac", "1", "-b:a", "192k",
      "-shortest",
      remuxVideo,
    ]);
    result.remuxed_video = remuxVideo;
  }

  writeFileSync(join(outDir, "sts-manifesto.json"), JSON.stringify(result, null, 2));
  console.log(JSON.stringify(result, null, 2));
}

async function main() {
  const [cmd, ...rest] = process.argv.slice(2);
  const { pos, opts } = parseArgs(rest);
  if (!cmd || cmd === "--help" || cmd === "-h") {
    console.log(`Uso: node --env-file=.env.local ferramentas/elevenlabs/elevenlabs_cli.mjs <quota|voices|tts|voice-changer> [opções]`);
    process.exit(0);
  }
  if (cmd === "quota") return await cmdQuota();
  if (cmd === "voices") return await cmdVoices();
  if (cmd === "tts") return await cmdTts(pos[0], opts);
  if (cmd === "voice-changer") return await cmdVoiceChanger(opts);
  die(`Comando desconhecido: ${cmd}`);
}

main().catch((err) => die(err?.message || String(err)));
