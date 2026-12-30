import json

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

SOURCE_LANGUAGE = "en"
CATEGORIES_FILE = settings.BASE_DIR / "finance" / "data" / "categories.json"


def flatten_keys(data, prefix=""):
	"""Turns {"common": {"save": "Save"}} into {"common.save": "Save"}."""
	flat = {}

	for key, value in data.items():
		path = key if prefix == "" else prefix + "." + key

		if isinstance(value, dict):
			flat.update(flatten_keys(value, path))
		else:
			flat[path] = value

	return flat


def unflatten_keys(flat):
	"""Turns {"common.save": "Save"} into {"common": {"save": "Save"}}."""
	nested = {}

	for path, value in flat.items():
		parts = path.split(".")
		node = nested

		for part in parts[:-1]:
			node = node.setdefault(part, {})

		node[parts[-1]] = value

	return nested


def category_key(name):
	"""Turns "Mobile Phone" into "MobilePhone", like normalizeTranslationKey in the frontend."""
	return "".join(name.split())


class Command(BaseCommand):
	help = "Reports frontend translation keys missing from each language."

	def add_arguments(self, parser):
		parser.add_argument(
			"--fix",
			action="store_true",
			help="Add the missing keys to each language file.",
		)
		parser.add_argument(
			"--language",
			help="Create a new language file, e.g. --language fr.",
		)

	def handle(self, *args, **options):
		locales = settings.BASE_DIR.parent / "frontend" / "src" / "locales"
		source = flatten_keys(self.load(locales / f"{SOURCE_LANGUAGE}.json"))
		self.check_categories(source)

		language = options["language"]
		fix = bool(options["fix"] or language)

		if language:
			new_file = locales / f"{language}.json"

			if new_file.exists():
				raise CommandError(f"{new_file.name} already exists.")

			self.install_model(language)
			self.save(new_file, {})

		for file in sorted(locales.glob("*.json")):
			if file.stem == SOURCE_LANGUAGE:
				continue

			target = flatten_keys(self.load(file))
			missing = [key for key in source if key not in target]

			self.stdout.write(f"{file.stem}: {len(missing)} missing keys")
			for key in missing:
				self.stdout.write(f"  - {key}")

			if fix and missing:
				self.install_model(file.stem)
				for key in missing:
					target[key] = self.translate(source[key], file.stem)

				ordered = {key: target[key] for key in source if key in target}
				extra = {
					key: value for key, value in target.items() if key not in source
				}
				ordered.update(extra)

				self.save(file, unflatten_keys(ordered))
				self.stdout.write(
					f"{file.stem}: wrote {len(missing)} keys to {file.name}"
				)

	def load(self, path):
		return json.loads(path.read_text(encoding="utf-8"))

	def check_categories(self, source):
		"""Reports seeded categories and subcategories with no key in the source language."""
		keys = []

		for category in self.load(CATEGORIES_FILE):
			keys.append(f"categories.{category_key(category['name'])}")

			for subcategory in category["subcategories"]:
				keys.append(f"subcategories.{category_key(subcategory['name'])}")

		keys = list(dict.fromkeys(keys))

		missing = [key for key in keys if key not in source]

		self.stdout.write(f"{SOURCE_LANGUAGE}: {len(missing)} missing category keys")
		for key in missing:
			self.stdout.write(f"  - {key}")

	def save(self, path, data):
		text = json.dumps(data, indent="\t", ensure_ascii=False)
		path.write_text(text + "\n", encoding="utf-8")

	def install_model(self, language):
		"""Downloads the Argos model for SOURCE_LANGUAGE -> language if it is missing."""
		try:
			import argostranslate.package
		except ImportError as error:
			raise CommandError(
				"Argos Translate is not installed. "
				"Run: pip install -r requirements-translations.txt"
			) from error

		installed = argostranslate.package.get_installed_packages()
		if any(
			package.from_code == SOURCE_LANGUAGE and package.to_code == language
			for package in installed
		):
			return

		self.stdout.write(f"Downloading the {SOURCE_LANGUAGE} -> {language} model...")
		argostranslate.package.update_package_index()
		available = argostranslate.package.get_available_packages()
		model = next(
			(
				package
				for package in available
				if package.from_code == SOURCE_LANGUAGE and package.to_code == language
			),
			None,
		)

		if model is None:
			raise CommandError(
				f"Argos has no model for {SOURCE_LANGUAGE} -> {language}."
			)

		argostranslate.package.install_from_path(model.download())

	def translate(self, text, language):
		import argostranslate.translate

		return argostranslate.translate.translate(text, SOURCE_LANGUAGE, language)
