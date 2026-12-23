// External action gate for Pi: a tool_call extension that asks external-action-gate.sh,
// the same script the Claude Code hook runs, about every bash command the model starts.
// Install both files as copies in one folder (hooks/README.md has the commands).
//
// A command runs unasked only when the script exits 0 and prints nothing. A valid "ask"
// goes to the user. Anything else blocks: script or bash missing, timeout, unknown output,
// or no UI to ask in. Do not catch errors here: Pi blocks the call when a handler throws.
import { spawnSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const GATE = join(dirname(fileURLToPath(import.meta.url)), "external-action-gate.sh");
const TIMEOUT_MS = 10_000;

// What the dialog shows: no control or invisible characters, and short enough for an 80x24
// terminal. Pi does not scroll a dialog, and Enter means yes even with Yes/No off screen.
// The last line keeps its last 32 characters or more: that is where "&& git push" sits.
function shown(command) {
	const lines = command
		.trimEnd()
		.replace(/\t/g, " ")
		.replace(/(?!\n)[\p{C}\p{Zl}\p{Zp}]/gu, "?")
		.split("\n");
	const budget = /[\u1100-\uffff]/.test(command) ? 225 : 450; // these can be two columns wide
	const half = Math.floor(budget / (lines.length > 4 ? 6 : lines.length) / 2);
	const cut = lines.map((line, i) => {
		if (line.length <= 2 * half) return line;
		const end = i === lines.length - 1 ? Math.max(half, 32) : half;
		return `${line.slice(0, 2 * half - end)} [${line.length - 2 * half} characters not shown] ${line.slice(-end)}`;
	});
	if (cut.length <= 6) return cut.join("\n");
	return [...cut.slice(0, 4), `[${cut.length - 5} lines not shown: say no unless you have read them]`, ...cut.slice(-1)].join("\n");
}

export default function (pi) {
	pi.on("tool_call", async (event, ctx) => {
		if (event.toolName !== "bash") return undefined;

		// An empty or cut-off copy exits 0 in silence, which would read as "allow".
		if (!readFileSync(GATE, "utf8").trimEnd().endsWith("exit 0")) {
			return { block: true, reason: `external-action-gate is incomplete, command blocked: ${GATE}` };
		}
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

		const allowed = await ctx.ui.confirm(reason, shown(String(event.input.command)));
		return allowed === true ? undefined : { block: true, reason: `${reason}. The user said no` };
	});
}
