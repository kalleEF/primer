#!/usr/bin/env node
/**
 * Stands in for Claude Code during the tests. It understands the same options, follows the same
 * output format, and writes every call to the file named by FAKE_CLAUDE_LOG.
 */

import { appendFileSync, readFileSync } from "node:fs";

const args = process.argv.slice(2);
const option = (name) => (args.includes(name) ? args[args.indexOf(name) + 1] : undefined);
const print = (value) =>
  process.stdout.write(`${typeof value === "string" ? value : JSON.stringify(value)}\n`);
const pause = (time) => new Promise((resolve) => setTimeout(resolve, time));

if (args[0] === "--version") {
  print("2.1.358 (Claude Code)");
} else if (args[0] === "--help") {
  print(readFileSync(new URL("claude-help.txt", import.meta.url), "utf8"));
} else if (args[0] === "auth") {
  print({ loggedIn: true, authMethod: "claude.ai", email: "learner@example.org" });
} else {
  await reply();
}

async function reply() {
  let message = "";
  for await (const part of process.stdin.setEncoding("utf8")) message += part;
  appendFileSync(
    process.env.FAKE_CLAUDE_LOG,
    `${JSON.stringify({
      args,
      message,
      instructions: readFileSync(option("--system-prompt-file"), "utf8"),
      folder: process.cwd(),
      apiKey: process.env.ANTHROPIC_API_KEY ?? null,
    })}\n`,
  );

  if (option("--json-schema")) {
    // The first criterion counts as met, all others as partly met.
    const ids = JSON.parse(option("--json-schema")).properties.criteria.items.properties.id.enum;
    const answer = message.match(/<learner_answer>\n([\s\S]*)\n<\/learner_answer>/)[1];
    // Claude Code lists the form for the result among the tools
    const tools = answer.includes("[tools]") ? ["Write", "StructuredOutput"] : ["StructuredOutput"];
    print({ type: "system", subtype: "init", tools, mcp_servers: [], model: "claude-test" });
    if (answer.includes("[limit]")) return failure("You've hit your session limit · resets 3pm");
    if (answer.includes("[slow]")) await pause(5000);
    print({
      type: "result",
      subtype: "success",
      is_error: false,
      result: "",
      structured_output: {
        criteria: ids.map((id, index) => ({
          id,
          verdict: index === 0 ? "met" : "partly",
          reason:
            index === 0 ? "You name the full size of each value." : "The number of values is only implied.",
          evidence: index === 0 ? answer.slice(0, 40) : "",
        })),
        advice: "Say that the number of values stays the same.",
      },
    });
    return;
  }

  const session = option("--resume") ?? option("--session-id");
  if (message.includes("[lost]") && option("--resume")) {
    process.stderr.write(`No conversation found with session ID: ${session}\n`);
    process.exitCode = 1;
    return;
  }
  const tools = message.includes("[tools]")
    ? ["Read", "Write"]
    : option("--tools").split(",").filter(Boolean);
  print({
    type: "system",
    subtype: "init",
    tools,
    mcp_servers: [],
    model: "claude-test",
    session_id: session,
  });
  if (message.includes("[limit]")) return failure("You've hit your session limit · resets 3pm");

  const delta = (text) =>
    print({
      type: "stream_event",
      event: { type: "content_block_delta", index: 0, delta: { type: "text_delta", text } },
      parent_tool_use_id: null,
    });
  const start = () =>
    print({
      type: "stream_event",
      event: { type: "content_block_start", index: 0, content_block: { type: "text", text: "" } },
      parent_tool_use_id: null,
    });
  if (message.includes("[web]")) {
    for (const [name, input] of [
      ["WebSearch", { query: "arithmetic mean history" }],
      ["WebFetch", { url: "https://example.org/mean", prompt: "x" }],
    ]) {
      print({
        type: "assistant",
        message: { content: [{ type: "tool_use", name, input }] },
        parent_tool_use_id: null,
      });
    }
  }
  start();
  const text =
    "The mean adds up **all values** and divides by their number, so $\\bar{x} = 15/3 = 5$ {C1}.\n\n" +
    "<script>alert(1)</script>\n\nWhat happens to the mean if the largest value doubles?";
  for (const word of text.split(/(?<= )/)) {
    delta(word);
    await pause(message.includes("[slow]") ? 250 : 5);
  }
  print({ type: "result", subtype: "success", is_error: false, result: text, session_id: session });
}

function failure(text) {
  print({ type: "result", subtype: "success", is_error: true, result: text });
  process.exitCode = 1;
}
