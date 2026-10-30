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


class Command(BaseCommand):
	help = "Reports frontend translation keys missing from each language."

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

	def load(self, path):
		return json.loads(path.read_text(encoding="utf-8"))
