import en from "./en.json";
import pt from "./pt.json";

export const DEFAULT_LANGUAGE = "pt";

// Every language the app supports. To add one, create its file with
// `manage.py check_translations --language <code>` and add it here.
export const LANGUAGES = [
	{ code: "pt", label: "PT", locale: "pt-PT", messages: pt },
	{ code: "en", label: "EN", locale: "en-US", messages: en },
];

// Returns the language with this code, or undefined.
export function findLanguage(code) {
	return LANGUAGES.find((language) => language.code === code);
}

export function isSupportedLanguage(code) {
	return findLanguage(code) !== undefined;
}

// Returns the Intl locale for dates and numbers, e.g. "pt-PT".
export function getLocale(code) {
	return (findLanguage(code) ?? findLanguage(DEFAULT_LANGUAGE)).locale;
}
