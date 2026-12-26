import "dotenv/config";
import Anthropic from "@anthropic-ai/sdk";
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";

const server = new McpServer({
  name: "mamasjo-assist-ai",
  version: "0.1.0",
});

server.tool(
  "mamasjo_status",
  "Return basic status information about the local MamasJo Assist AI MCP server.",
  {},
  async () => ({
    content: [{
      type: "text",
      text: "MamasJo Assist AI MCP online. Device-control actions are not enabled in this starter.",
    }],
  }),
);

server.tool(
  "ask_mamasjo",
  "Ask MamasJo Assist AI a question using the Anthropic Messages API. This tool generates text only and does not perform device actions.",
  { prompt: z.string().min(1).max(8000) },
  async ({ prompt }) => {
    const apiKey = process.env.ANTHROPIC_API_KEY;
    if (!apiKey) {
      return {
        isError: true,
        content: [{
          type: "text",
          text: "ANTHROPIC_API_KEY belum dikonfigurasi. Isi mcp-server/.env lalu jalankan ulang server.",
        }],
      };
    }

    try {
      const anthropic = new Anthropic({ apiKey });
      const response = await anthropic.messages.create({
        model: process.env.MAMASJO_MODEL || "claude-3-5-sonnet-latest",
        max_tokens: 1200,
        system: "You are MamasJo Assist AI, a helpful personal AI assistant. Be clear and practical. Ask before consequential device actions.",
        messages: [{ role: "user", content: prompt }],
      });

      const answer = response.content
        .filter((part) => part.type === "text")
        .map((part) => part.text)
        .join("\n");

      return {
        content: [{ type: "text", text: answer || "No text response returned." }],
      };
    } catch (error) {
      const message = error instanceof Error ? error.message : "Unknown API error";
      return {
        isError: true,
        content: [{ type: "text", text: `MamasJo Assist AI request failed: ${message}` }],
      };
    }
  },
);

const transport = new StdioServerTransport();
await server.connect(transport);
