import "dotenv/config";
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";

const server = new McpServer({ name: "mamasjo-assist-ai", version: "1.0.0" });
const apiUrl = (process.env.MAMASJO_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");
const headers = () => ({
  "Content-Type": "application/json",
  ...(process.env.MAMASJO_API_TOKEN ? { Authorization: `Bearer ${process.env.MAMASJO_API_TOKEN}` } : {}),
});

server.tool("mamasjo_status", "Check whether the MamasJo Core API is reachable and configured.", {}, async () => {
  try {
    const response = await fetch(`${apiUrl}/health`, { signal: AbortSignal.timeout(5000) });
    const data = await response.json() as { ok?: boolean; ai_configured?: boolean; version?: string };
    return { content: [{ type: "text", text: `MamasJo Core API ${response.ok && data.ok ? "online" : "not ready"}. AI configured: ${Boolean(data.ai_configured)}. Version: ${data.version || "unknown"}.` }] };
  } catch {
    return { isError: true, content: [{ type: "text", text: `Core API tidak dapat dijangkau di ${apiUrl}. Jalankan core/run-windows.ps1 terlebih dahulu.` }] };
  }
});

server.tool("ask_mamasjo", "Send a text question to the shared MamasJo AI Core API. Does not perform device actions.", {
  prompt: z.string().min(1).max(8000),
}, async ({ prompt }) => {
  try {
    const response = await fetch(`${apiUrl}/chat`, {
      method: "POST", headers: headers(), body: JSON.stringify({ message: prompt }),
      signal: AbortSignal.timeout(90000),
    });
    const data = await response.json() as { reply?: string; detail?: string };
    if (!response.ok) throw new Error(data.detail || `HTTP ${response.status}`);
    return { content: [{ type: "text", text: data.reply || "Tidak ada jawaban dari Core API." }] };
  } catch (error) {
    const message = error instanceof Error ? error.message : "Unknown error";
    return { isError: true, content: [{ type: "text", text: `MamasJo Core API error: ${message}` }] };
  }
});

await server.connect(new StdioServerTransport());
