import { describe, expect, it } from "vitest";
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";

import { LANGUAGES } from "./languages";
import en from "./en.json";
import pt from "./pt.json";

// Turns { common: { save: "..." } } into ["common.save"].
function flattenKeys(object, prefix = "") {
	const keys = [];

	for (const [key, value] of Object.entries(object)) {
		const path = prefix === "" ? key : `${prefix}.${key}`;

		if (typeof value === "object" && value !== null) {
			keys.push(...flattenKeys(value, path));
		} else {
			keys.push(path);
		}
	}

	return keys;
}

// The frontend source folder (this file lives in src/locales/).
const SRC_DIR = join(import.meta.dirname, "..");

// Matches t("some.key") and captures some.key.
const T_CALL = /\bt\("([^"]+)"/g;

// Returns every key used through a literal t("...") call in src/.
function findUsedKeys() {
	const keys = new Set();

	const files = readdirSync(SRC_DIR, { recursive: true }).filter(
		(file) =>
			(file.endsWith(".jsx") || file.endsWith(".js")) &&
			!file.includes(".test."),
	);

	for (const file of files) {
		const content = readFileSync(join(SRC_DIR, file), "utf8");

		for (const match of content.matchAll(T_CALL)) {
			keys.add(match[1]);
		}
	}

	return [...keys];
}

describe("locales", () => {
	it("pt and en have the same keys", () => {
		const ptKeys = flattenKeys(pt);
		const enKeys = flattenKeys(en);

		const missingInPt = enKeys.filter((key) => !ptKeys.includes(key));
		const missingInEn = ptKeys.filter((key) => !enKeys.includes(key));

		expect(missingInPt).toEqual([]);
		expect(missingInEn).toEqual([]);
	});

	it("every literal t() key exists in the locales", () => {
		const ptKeys = flattenKeys(pt);

		const missing = findUsedKeys()
			.filter((key) => !ptKeys.includes(key))
			.sort();

		expect(missing).toEqual([]);
	});

	it("every locale file is in LANGUAGES", () => {
		const files = readdirSync(import.meta.dirname)
			.filter((file) => file.endsWith(".json"))
			.map((file) => file.replace(".json", ""));

		const codes = LANGUAGES.map((language) => language.code);

		expect(codes.sort()).toEqual(files.sort());
	});
});
