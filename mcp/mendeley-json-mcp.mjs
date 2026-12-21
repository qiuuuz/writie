#!/usr/bin/env node
/**
 * writie Hybrid Mendeley & Zotero JSON MCP Server (Zero-Dependency Node.js Stdio MCP).
 *
 * Implements Model Context Protocol (JSON-RPC 2.0 over stdio) using ONLY Node.js built-ins.
 * Supports:
 *   1. Local Mendeley CSL-JSON OR Zotero CSL-JSON / Better BibTeX JSON (zero OAuth/API key required!)
 *   2. Optional Mendeley Cloud REST API JSON (https://api.mendeley.com/documents) when MENDELEY_ACCESS_TOKEN is set.
 *
 * Environment variables:
 *   MENDELEY_JSON_PATH     - Path to local Mendeley or Zotero CSL-JSON file (default auto-detect)
 *   ZOTERO_JSON_PATH       - Optional fallback path to local Zotero CSL-JSON / Better BibTeX JSON
 *   MENDELEY_ACCESS_TOKEN  - Optional OAuth2 Bearer token for live Mendeley Cloud API
 */

import fs from "node:fs";
import path from "node:path";
import readline from "node:readline";

const SERVER_INFO = { name: "writie-mendeley-json", version: "1.1.0" };
const PROTOCOL_VERSION = "2024-11-05";

const ALLOWED_HTTPS_HOSTS = new Set(["doi.org", "api.crossref.org", "api.mendeley.com"]);

function resolveLibraryPath(explicitPath) {
  if (explicitPath) return path.resolve(explicitPath);
  if (process.env.MENDELEY_JSON_PATH) return path.resolve(process.env.MENDELEY_JSON_PATH);
  if (process.env.ZOTERO_JSON_PATH) return path.resolve(process.env.ZOTERO_JSON_PATH);
  const candidates = [
    path.resolve("references/mendeley-library.json"),
    path.resolve("references/zotero-library.json"),
    path.resolve("mendeley-library.json"),
    path.resolve("zotero-library.json"),
    path.resolve("mendeley.json"),
    path.resolve("zotero.json"),
    path.resolve("references/references.json")
  ];
  for (const c of candidates) {
    if (fs.existsSync(c)) return c;
  }
  return candidates[0];
}

function normalizeZoteroOrCslItem(raw) {
  if (!raw || typeof raw !== "object") return raw;
  // Handle Zotero Better BibTeX JSON (`creators`, `publicationTitle`, `date`, `citekey`)
  if (!raw.author && Array.isArray(raw.creators)) {
    raw.author = raw.creators
      .filter((c) => !c.creatorType || c.creatorType === "author")
      .map((c) => (c.name ? { literal: c.name } : { family: c.lastName || "", given: c.firstName || "" }));
  }
  if (!raw["container-title"] && raw.publicationTitle) raw["container-title"] = raw.publicationTitle;
  if (!raw.id && (raw.citekey || raw.citationKey || raw.itemKey)) raw.id = raw.citekey || raw.citationKey || raw.itemKey;
  if (!raw.issued && raw.date) raw.issued = { raw: String(raw.date) };
  if (!raw.DOI && raw.doi) raw.DOI = raw.doi;
  return raw;
}

function loadLocalCslJson(filePath) {
  if (!fs.existsSync(filePath)) return [];
  const raw = fs.readFileSync(filePath, "utf8").trim();
  if (!raw) return [];
  const parsed = JSON.parse(raw);
  const arr = Array.isArray(parsed)
    ? parsed
    : Array.isArray(parsed.items)
      ? parsed.items
      : Array.isArray(parsed.references)
        ? parsed.references
        : [];
  return arr.map(normalizeZoteroOrCslItem);
}

function saveLocalCslJson(filePath, items) {
  fs.mkdirSync(path.dirname(filePath), { recursive: true });
  fs.writeFileSync(filePath, JSON.stringify(items, null, 2) + "\n", "utf8");
}

function extractYear(item) {
  const dp = item?.issued?.["date-parts"]?.[0]?.[0];
  if (dp) return Number(dp);
  if (item?.year) return Number(item.year);
  const raw = String(item?.issued?.raw || item?.issued?.literal || "");
  const m = raw.match(/\d{4}/);
  return m ? Number(m[0]) : null;
}

function extractAuthors(item) {
  const list = item?.author || item?.authors || [];
  if (!Array.isArray(list)) return [];
  return list.map((a) => {
    if (typeof a === "string") return a;
    if (a.literal) return a.literal;
    const fam = a.family || a.last_name || "";
    const giv = a.given || a.first_name || "";
    return `${fam}${giv ? ", " + giv : ""}`.trim();
  }).filter(Boolean);
}

function formatApa7(item) {
  const authors = extractAuthors(item);
  const authStr = authors.length === 0
    ? "Unknown Author"
    : authors.length <= 2
      ? authors.join(" & ")
      : `${authors[0]}, et al.`;
  const yr = extractYear(item) || "n.d.";
  const title = item.title || "Untitled";
  const venue = item["container-title"] || item.source || "";
  const vol = item.volume ? `, ${item.volume}` : "";
  const iss = item.issue ? `(${item.issue})` : "";
  const pg = item.page || item.pages ? `, ${item.page || item.pages}` : "";
  const doi = item.DOI || item.doi || item.identifiers?.doi;
  const doiStr = doi ? ` https://doi.org/${String(doi).replace(/^https?:\/\/doi\.org\//i, "")}` : "";
  return `${authStr} (${yr}). ${title}.${venue ? ` *${venue}*${vol}${iss}${pg}.` : ""}${doiStr}`;
}

function formatBibtex(item) {
  const authors = extractAuthors(item);
  const first = (authors[0] || "ref").split(",")[0].replace(/[^a-zA-Z0-9]/g, "").toLowerCase() || "ref";
  const yr = extractYear(item) || "nd";
  const kw = (String(item.title || "work").match(/[a-zA-Z]{4,}/)?.[0] || "work").toLowerCase();
  const key = item.id && /^[a-zA-Z0-9_:-]+$/.test(String(item.id)) ? item.id : `${first}${yr}${kw}`;
  const t = String(item.type || "article-journal").toLowerCase();
  const btype = t.includes("book") ? "book" : t.includes("paper-conference") ? "inproceedings" : "article";
  const doi = item.DOI || item.doi || item.identifiers?.doi || "";
  const venue = item["container-title"] || item.source || "";
  const lines = [`@${btype}{${key},`];
  if (authors.length) lines.push(`  author = {${authors.join(" and ")}},`);
  lines.push(`  title = {${item.title || "Untitled"}},`);
  if (venue) lines.push(`  ${btype === "inproceedings" ? "booktitle" : "journal"} = {${venue}},`);
  if (yr !== "nd") lines.push(`  year = {${yr}},`);
  if (item.volume) lines.push(`  volume = {${item.volume}},`);
  if (item.issue) lines.push(`  number = {${item.issue}},`);
  if (item.page || item.pages) lines.push(`  pages = {${item.page || item.pages}},`);
  if (doi) lines.push(`  doi = {${String(doi).replace(/^https?:\/\/doi\.org\//i, "")}},`);
  lines[lines.length - 1] = lines[lines.length - 1].replace(/,$/, "");
  lines.push("}");
  return lines.join("\n");
}

async function safeFetchJson(url, headers = {}) {
  const parsed = new URL(url);
  if (parsed.protocol !== "https:" || !ALLOWED_HTTPS_HOSTS.has(parsed.hostname)) {
    throw new Error(`Blocked non-allowlisted endpoint: ${url}`);
  }
  const resp = await fetch(url, {
    headers: { "User-Agent": "WritieMendeleyMCP/1.0", ...headers }
  });
  if (!resp.ok) throw new Error(`HTTP ${resp.status} from ${parsed.hostname}`);
  return resp.json();
}

/* ============================================================================
   MCP TOOL DEFINITIONS
   ============================================================================ */
const TOOLS = [
  {
    name: "mendeley_status",
    description: "Check active Mendeley local CSL-JSON library path, item count, and optional Mendeley Cloud API status.",
    inputSchema: {
      type: "object",
      properties: {
        library_path: { type: "string", description: "Optional explicit path to Mendeley CSL-JSON file" }
      }
    }
  },
  {
    name: "mendeley_search",
    description: "Search real references inside the user's Mendeley CSL-JSON library (or Mendeley Cloud API if MENDELEY_ACCESS_TOKEN is set).",
    inputSchema: {
      type: "object",
      properties: {
        query: { type: "string", description: "Search keyword(s) matching title, abstract, venue, or DOI" },
        author: { type: "string", description: "Optional author surname filter" },
        year_from: { type: "integer", description: "Optional minimum publication year" },
        limit: { type: "integer", description: "Max results to return (default 10)" },
        source: { type: "string", enum: ["local", "cloud"], description: "Use 'local' CSL-JSON (default) or 'cloud' Mendeley REST API" },
        library_path: { type: "string", description: "Optional explicit path to local Mendeley CSL-JSON file" }
      },
      required: ["query"]
    }
  },
  {
    name: "mendeley_get_citation",
    description: "Retrieve full metadata and formatted citation (apa7, bibtex, or csl-json) for a specific Mendeley item by ID or DOI.",
    inputSchema: {
      type: "object",
      properties: {
        id_or_doi: { type: "string", description: "Item ID or DOI from Mendeley library" },
        format: { type: "string", enum: ["apa7", "bibtex", "csl-json"], description: "Output format (default: apa7)" },
        library_path: { type: "string", description: "Optional explicit path to local Mendeley CSL-JSON file" }
      },
      required: ["id_or_doi"]
    }
  },
  {
    name: "mendeley_add_from_doi",
    description: "Fetch verified CSL-JSON metadata from https://doi.org/<doi> and append it to the local Mendeley CSL-JSON file (deduplicated by DOI) for import back into Mendeley.",
    inputSchema: {
      type: "object",
      properties: {
        doi: { type: "string", description: "Digital Object Identifier (e.g., 10.1038/s41586-021-03819-2)" },
        library_path: { type: "string", description: "Optional explicit path to local Mendeley CSL-JSON file" }
      },
      required: ["doi"]
    }
  },
  {
    name: "mendeley_recency_audit",
    description: "Audit the user's Mendeley CSL-JSON library for primary journal ratio and 5-year / 10-year recency compliance (SINTA/OJS/thesis standard).",
    inputSchema: {
      type: "object",
      properties: {
        years: { type: "integer", description: "Recency window in years (default 10)" },
        library_path: { type: "string", description: "Optional explicit path to local Mendeley CSL-JSON file" }
      }
    }
  }
];

async function handleToolCall(name, args = {}) {
  const libPath = resolveLibraryPath(args.library_path);

  if (name === "mendeley_status") {
    const exists = fs.existsSync(libPath);
    const items = exists ? loadLocalCslJson(libPath) : [];
    return {
      mode: process.env.MENDELEY_ACCESS_TOKEN ? "hybrid (local CSL-JSON + Mendeley Cloud API)" : "local CSL-JSON",
      library_path: libPath,
      library_exists: exists,
      local_item_count: items.length,
      cloud_token_configured: Boolean(process.env.MENDELEY_ACCESS_TOKEN)
    };
  }

  if (name === "mendeley_search") {
    const limit = Math.min(50, Math.max(1, Number(args.limit || 10)));
    if (args.source === "cloud") {
      const token = process.env.MENDELEY_ACCESS_TOKEN;
      if (!token) {
        return { error: "MENDELEY_ACCESS_TOKEN is not set. Export CSL-JSON locally or configure your Mendeley OAuth token." };
      }
      const url = `https://api.mendeley.com/documents?limit=${limit}&view=bib`;
      const docs = await safeFetchJson(url, { Authorization: `Bearer ${token}` });
      const q = String(args.query || "").toLowerCase();
      const filtered = (Array.isArray(docs) ? docs : []).filter((d) =>
        JSON.stringify(d).toLowerCase().includes(q)
      );
      return { source: "mendeley-cloud-api", count: filtered.length, results: filtered.slice(0, limit) };
    }

    const items = loadLocalCslJson(libPath);
    const terms = String(args.query || "").toLowerCase().split(/\s+/).filter(Boolean);
    const authorFilter = String(args.author || "").toLowerCase();
    const yearFrom = args.year_from ? Number(args.year_from) : null;

    const matches = items.filter((item) => {
      const hay = `${item.title || ""} ${item.abstract || ""} ${item["container-title"] || ""} ${item.DOI || ""}`.toLowerCase();
      if (terms.length && !terms.every((t) => hay.includes(t))) return false;
      if (authorFilter && !extractAuthors(item).join(" ").toLowerCase().includes(authorFilter)) return false;
      const yr = extractYear(item);
      if (yearFrom && (!yr || yr < yearFrom)) return false;
      return true;
    }).slice(0, limit);

    return {
      source: "local-csl-json",
      library_path: libPath,
      total_in_library: items.length,
      matched: matches.length,
      results: matches.map((m) => ({
        id: m.id,
        title: m.title,
        year: extractYear(m),
        authors: extractAuthors(m),
        venue: m["container-title"] || m.publisher || null,
        doi: m.DOI || m.doi || null,
        apa7: formatApa7(m)
      }))
    };
  }

  if (name === "mendeley_get_citation") {
    const items = loadLocalCslJson(libPath);
    const target = String(args.id_or_doi || "").trim().toLowerCase().replace(/^https?:\/\/doi\.org\//i, "");
    const found = items.find((it) => {
      const id = String(it.id || "").toLowerCase();
      const doi = String(it.DOI || it.doi || "").toLowerCase().replace(/^https?:\/\/doi\.org\//i, "");
      return id === target || (doi && doi === target);
    });
    if (!found) return { error: `Item '${args.id_or_doi}' not found in ${libPath}` };
    const fmt = args.format || "apa7";
    return {
      id: found.id,
      doi: found.DOI || found.doi || null,
      format: fmt,
      citation: fmt === "bibtex" ? formatBibtex(found) : fmt === "csl-json" ? found : formatApa7(found)
    };
  }

  if (name === "mendeley_add_from_doi") {
    const cleanDoi = String(args.doi || "").trim().replace(/^https?:\/\/(dx\.)?doi\.org\//i, "").replace(/^doi:/i, "");
    if (!cleanDoi) return { error: "Invalid DOI." };
    const cslItem = await safeFetchJson(`https://doi.org/${encodeURIComponent(cleanDoi)}`, {
      Accept: "application/vnd.citationstyles.csl+json"
    });
    const items = loadLocalCslJson(libPath);
    const exists = items.some((it) => String(it.DOI || it.doi || "").toLowerCase() === cleanDoi.toLowerCase());
    if (exists) {
      return { status: "already_exists", doi: cleanDoi, library_path: libPath, total_items: items.length };
    }
    items.push(cslItem);
    saveLocalCslJson(libPath, items);
    return {
      status: "added",
      doi: cleanDoi,
      title: cslItem.title,
      library_path: libPath,
      total_items: items.length,
      apa7: formatApa7(cslItem)
    };
  }

  if (name === "mendeley_recency_audit") {
    const items = loadLocalCslJson(libPath);
    const years = Number(args.years || 10);
    const nowYear = new Date().getFullYear();
    let primary = 0;
    let recent = 0;
    let last5 = 0;
    for (const it of items) {
      const t = String(it.type || "").toLowerCase();
      if (t.includes("article") || t.includes("paper-conference")) primary++;
      const yr = extractYear(it);
      if (yr && yr >= nowYear - years) recent++;
      if (yr && yr >= nowYear - 5) last5++;
    }
    const n = items.length || 1;
    return {
      library_path: libPath,
      total_items: items.length,
      primary_journal_pct: Number(((primary / n) * 100).toFixed(1)),
      within_last_years_pct: Number(((recent / n) * 100).toFixed(1)),
      within_last_5_years_pct: Number(((last5 / n) * 100).toFixed(1)),
      window_years: years
    };
  }

  throw new Error(`Unknown tool: ${name}`);
}

/* ============================================================================
   JSON-RPC 2.0 STDIO TRANSPORT LOOP
   ============================================================================ */
function send(msg) {
  process.stdout.write(JSON.stringify(msg) + "\n");
}

const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });

rl.on("line", async (line) => {
  const trimmed = line.trim();
  if (!trimmed) return;
  let req;
  try {
    req = JSON.parse(trimmed);
  } catch {
    return;
  }

  const { id, method, params } = req;
  if (method === "notifications/initialized" || id === undefined) return;

  try {
    if (method === "initialize") {
      send({
        jsonrpc: "2.0",
        id,
        result: {
          protocolVersion: PROTOCOL_VERSION,
          capabilities: { tools: {} },
          serverInfo: SERVER_INFO
        }
      });
      return;
    }

    if (method === "tools/list") {
      send({ jsonrpc: "2.0", id, result: { tools: TOOLS } });
      return;
    }

    if (method === "tools/call") {
      const result = await handleToolCall(params?.name, params?.arguments || {});
      send({
        jsonrpc: "2.0",
        id,
        result: {
          content: [{ type: "text", text: JSON.stringify(result, null, 2) }]
        }
      });
      return;
    }

    send({ jsonrpc: "2.0", id, error: { code: -32601, message: `Method not found: ${method}` } });
  } catch (err) {
    send({
      jsonrpc: "2.0",
      id,
      result: {
        isError: true,
        content: [{ type: "text", text: `Error: ${err.message}` }]
      }
    });
  }
});
