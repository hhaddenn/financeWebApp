import json

from django.conf import settings
from django.core.management.base import BaseCommand

SOURCE_LANGUAGE = "en"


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


class Command(BaseCommand):
	help = "Reports frontend translation keys missing from each language."

	def add_arguments(self, parser):
		parser.add_argument(
			"--fix",
			action="store_true",
			help="Add the missing keys to each language file.",
		)

	def handle(self, *args, **options):
		locales = settings.BASE_DIR.parent / "frontend" / "src" / "locales"
		source = flatten_keys(self.load(locales / f"{SOURCE_LANGUAGE}.json"))

		for file in sorted(locales.glob("*.json")):
			if file.stem == SOURCE_LANGUAGE:
				continue

			target = flatten_keys(self.load(file))
			missing = [key for key in source if key not in target]

			self.stdout.write(f"{file.stem}: {len(missing)} missing keys")
			for key in missing:
				self.stdout.write(f"  - {key}")

			if options["fix"] and missing:
				for key in missing:
					target[key] = f"[{file.stem}] {source[key]}"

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

	def save(self, path, data):
		text = json.dumps(data, indent="\t", ensure_ascii=False)
		path.write_text(text + "\n", encoding="utf-8")
