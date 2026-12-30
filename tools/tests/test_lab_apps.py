"""The ShopKart capstone guides show the app and its catalogue exactly as tools/lab-apps/shopkart holds them."""
import html
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "tools" / "lab-apps" / "shopkart"
LABS = ROOT / "labs"


def blocks(n: int) -> list[str]:
    text = (LABS / f"azure-foundation.capstone-shopkart-{n}" / "guide.html").read_text(encoding="utf-8")
    return [html.unescape(b) for b in re.findall(r"<pre><code[^>]*>(.*?)</code></pre>", text, re.S)]


class ShopKartGuides(unittest.TestCase):
    def test_part_2_shows_the_files_the_image_is_built_from(self):
        shown = blocks(2)
        for name in ("app.py", "Dockerfile", "requirements.txt"):
            self.assertIn((APP / name).read_text(encoding="utf-8"), shown, f"{name} differs from the guide")

    def test_part_1_makes_the_seed_catalogue(self):
        seed = next(b for b in blocks(1) if "shopkart-seed" in b and "products.json" in b)
        self.assertIn((APP / "seed" / "products.json").read_text(encoding="utf-8"), seed)
        for name in ("mug", "tee", "cap"):
            svg = (APP / "seed" / f"{name}.svg").read_text(encoding="utf-8")
            fill = re.search(r'fill="(#[0-9a-f]{6})"', svg)[1]
            self.assertIn(f'"{name} {fill} ', seed)

    def test_the_image_and_the_names_are_the_same_in_every_part(self):
        text = "\n".join("\n".join(blocks(n)) for n in (1, 2, 3))
        self.assertIn("ghcr.io/webmagicinformatica/shopkart:1", text)
        for name in ("rg-azlab-capstone", "id-shopkart-web", "order-signing-key", "shopkart-web"):
            self.assertIn(name, text)


if __name__ == "__main__":
    unittest.main()
