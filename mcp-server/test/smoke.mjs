import assert from "node:assert/strict";
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";

const transport = new StdioClientTransport({
  command: process.execPath,
  args: ["dist/index.js"],
  env: { ...process.env, ANTHROPIC_API_KEY: "" },
});

const client = new Client(
  { name: "mamasjo-smoke-test", version: "0.1.0" },
  { capabilities: {} },
);

try {
  await client.connect(transport);

  const listed = await client.listTools();
  const names = listed.tools.map((tool) => tool.name);
  assert(names.includes("mamasjo_status"), "mamasjo_status tool is missing");
  assert(names.includes("ask_mamasjo"), "ask_mamasjo tool is missing");

  const status = await client.callTool({
    name: "mamasjo_status",
    arguments: {},
  });
  const statusText = (status.content ?? [])
    .filter((part) => part.type === "text")
    .map((part) => part.text)
    .join("\n");
  assert.match(statusText, /MamasJo Assist AI MCP online/);

  const missingKey = await client.callTool({
    name: "ask_mamasjo",
    arguments: { prompt: "Tes koneksi" },
  });
  assert.equal(missingKey.isError, true, "ask_mamasjo should clearly report missing API key");

  console.log("PASS: MCP handshake, tool discovery, status tool, and missing-key handling.");
} finally {
  await client.close();
}
