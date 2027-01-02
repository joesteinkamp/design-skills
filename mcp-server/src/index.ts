#!/usr/bin/env node
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { createServer } from "./server.js";

const server = createServer();

let shuttingDown = false;
const shutdown = () => {
  if (shuttingDown) return;
  shuttingDown = true;
  server.close().catch(() => {}).finally(() => process.exit(0));
};
process.once("SIGINT", shutdown);
process.once("SIGTERM", shutdown);
process.once("SIGHUP", shutdown);
process.stdin.once("end", shutdown);
process.stdin.once("close", shutdown);

server.connect(new StdioServerTransport()).catch((err) => {
  console.error("Failed to start MCP server:", err);
  process.exit(1);
});
