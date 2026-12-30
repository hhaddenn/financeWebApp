import { describe, expect, it } from "vitest";

import { getLocale, isSupportedLanguage } from "./languages";

describe("languages", () => {
	it("knows which languages are supported", () => {
		expect(isSupportedLanguage("en")).toBe(true);
		expect(isSupportedLanguage("fr")).toBe(false);
	});

	it("returns the locale of a language", () => {
		expect(getLocale("pt")).toBe("pt-PT");
		expect(getLocale("en")).toBe("en-US");
	});

	it("falls back to the default language's locale", () => {
		expect(getLocale("xx")).toBe("pt-PT");
	});
});
