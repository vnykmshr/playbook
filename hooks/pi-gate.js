// External action gate for Pi: a tool_call extension that asks external-action-gate.sh,
// the same script the Claude Code hook runs, about every bash command the model starts.
// Install both files as copies in one folder (hooks/README.md has the commands).
//
// A command runs unasked only when the script exits 0 and prints nothing. A valid "ask"
// goes to the user. Anything else blocks: script or bash missing, timeout, unknown output,
// or no UI to ask in. Do not catch errors here: Pi blocks the call when a handler throws.
import { spawnSync } from "node:child_process";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const GATE = join(dirname(fileURLToPath(import.meta.url)), "external-action-gate.sh");
const TIMEOUT_MS = 10_000;

// The dialog shows the command as text: no escape codes, no reordering characters.
const printable = (text) => text.replace(/[\x00-\x08\x0b-\x1f\x7f-\x9f\u200e\u200f\u202a-\u202e\u2066-\u2069]/g, "?");

export default function (pi) {
	pi.on("tool_call", async (event, ctx) => {
		if (event.toolName !== "bash") return undefined;

		const run = spawnSync("bash", [GATE], {
			input: JSON.stringify({ tool_name: "Bash", tool_input: { command: event.input.command } }),
			encoding: "utf8",
			timeout: TIMEOUT_MS,
			killSignal: "SIGKILL",
		});
		if (run.error || run.status !== 0) {
			const why = run.error?.code ?? `exit ${run.status}`;
			return { block: true, reason: `external-action-gate did not run (${why}), command blocked: ${GATE}` };
		}
		if (run.stdout.trim() === "") return undefined;

		const answer = JSON.parse(run.stdout).hookSpecificOutput;
		if (answer.permissionDecision !== "ask") {
			return { block: true, reason: "external-action-gate gave an unknown answer, command blocked" };
		}
		const reason = answer.permissionDecisionReason;
		if (!ctx.hasUI) return { block: true, reason: `${reason}. No one to ask in this mode: do not retry, tell the user` };

		const allowed = await ctx.ui.confirm(reason, printable(String(event.input.command)));
		return allowed === true ? undefined : { block: true, reason: `${reason}. The user said no` };
	});
}
