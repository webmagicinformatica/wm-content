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
    def test_part_2_writes_the_files_it_deploys(self):
        shown = "\n".join(blocks(2))
        for name in ("app.py", "requirements.txt"):
            heredoc = f"cat > {name} <<'EOF'\n" + (APP / name).read_text(encoding="utf-8") + "EOF"
            self.assertIn(heredoc, shown, f"{name} differs from the guide")
        self.assertIn("az webapp deploy", shown)
        self.assertNotIn("az acr", shown)  # no registry: free-credit subscriptions pause registry builds

    def test_part_1_makes_the_seed_catalogue(self):
        seed = next(b for b in blocks(1) if "shopkart-seed" in b and "products.json" in b)
        self.assertIn((APP / "seed" / "products.json").read_text(encoding="utf-8"), seed)
        for name in ("mug", "tee", "cap"):
            svg = (APP / "seed" / f"{name}.svg").read_text(encoding="utf-8")
            fill = re.search(r'fill="(#[0-9a-f]{6})"', svg)[1]
            self.assertIn(f'"{name} {fill} ', seed)

    def test_the_names_are_the_same_in_every_part(self):
        text = "\n".join("\n".join(blocks(n)) for n in (1, 2, 3))
        for name in ("rg-azlab-capstone", "id-shopkart-web", "order-signing-key", "app-shopkart-$TAG", "plan-shopkart",
                     "keyVaultReferenceIdentity", "@Microsoft.KeyVault(SecretUri=$SECRET)"):
            self.assertIn(name, text)


if __name__ == "__main__":
    unittest.main()
