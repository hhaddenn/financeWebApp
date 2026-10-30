import { Button } from "@/components/ui/button";
import { usePreferences } from "@/context/PreferencesContext";
import { LANGUAGES } from "@/locales/languages";

export default function LanguageSwitcher() {
	const { language, setLanguage } = usePreferences();

	return (
		<div className="flex items-center gap-2">
			{LANGUAGES.map((option) => (
				<Button
					key={option.code}
					type="button"
					variant={language === option.code ? "default" : "outline"}
					onClick={() => setLanguage(option.code)}
					aria-pressed={language === option.code}
				>
					{option.label}
				</Button>
			))}
		</div>
	);
}
