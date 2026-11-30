#!/usr/bin/env node
/**
 * Cliente HTTP leve para o servidor local do flow-mcp (http://127.0.0.1:8787).
 * Permite acionar Google Flow via linha de comando quando o daemon do flow-mcp está ativo,
 * complementando as tools MCP nativas (flow_status, flow_generate, flow_wait, etc.).
 *
 * Uso:
 *   node ferramentas/google_flow/flow_client.mjs status
 *   node ferramentas/google_flow/flow_client.mjs new-project "Projeto exemplo - Aula 01"
 *   node ferramentas/google_flow/flow_client.mjs call <metodo> '<json>'
 */

import { existsSync, readFileSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";

const PORT = Number(process.env.FLOW_MCP_PORT ?? 8787);
const TOKEN_FILE = join(homedir(), ".flow-mcp", "token");

function getToken() {
  if (!existsSync(TOKEN_FILE)) {
    throw new Error(`Token não encontrado em ${TOKEN_FILE}. Inicie o flow-mcp (npm run studio em ~/flow-mcp ou via MCP do Antigravity).`);
  }
  return readFileSync(TOKEN_FILE, "utf8").trim();
}

async function callFlow(method, body = {}) {
  const token = getToken();
  const res = await fetch(`http://127.0.0.1:${PORT}/api/${method}`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-Flow-Token": token,
    },
    body: JSON.stringify(body),
  });
  const text = await res.text();
  let parsed;
  try {
    parsed = JSON.parse(text);
  } catch {
    parsed = { raw: text };
  }
  if (!res.ok) {
    throw new Error(`flow-mcp /api/${method} (${res.status}): ${JSON.stringify(parsed)}`);
  }
  return parsed;
}

async function main() {
  const [cmd, arg1, arg2] = process.argv.slice(2);
  if (!cmd || cmd === "--help") {
    console.log("Uso: node ferramentas/google_flow/flow_client.mjs <status|new-project|assets|call> [args]");
    process.exit(0);
  }
  let out;
  if (cmd === "status") out = await callFlow("status", {});
  else if (cmd === "assets") out = await callFlow("assets", {});
  else if (cmd === "new-project") out = await callFlow("new_project", { title: arg1 || undefined });
  else if (cmd === "call") out = await callFlow(arg1, arg2 ? JSON.parse(arg2) : {});
  else throw new Error(`Comando desconhecido: ${cmd}`);
  console.log(JSON.stringify(out, null, 2));
}

main().catch((err) => {
  console.error(`Erro: ${err.message}`);
  process.exit(1);
});
