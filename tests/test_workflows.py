"""Workflow fayllari uchun himoya: navbatdagi run eski holatni ko'rmasin."""
from __future__ import annotations

import unittest
from pathlib import Path

WORKFLOWS = Path(__file__).resolve().parent.parent / ".github" / "workflows"
CHECKOUT = "uses: actions/checkout@"
PINNED = "ref: ${{ github.ref }}"


class CheckoutRefTest(unittest.TestCase):
    """21-noyabrda GW11 statistikasi kanalga ikki marta chiqdi.

    Run 2114 soat 09:00 da ishga tushib, post vaqtini kutib turdi. Shu
    orada 11:00 dagi cron run 2116 ni navbatga qo'ydi. GitHub
    `workflow_dispatch` run'iga ishga tushirilgan paytdagi commit'ni
    biriktiradi — ya'ni 11:00 dagi, holat hali yozilmagan commit'ni.
    2114 postni chiqarib, holatni saqlagach, 2116 o'sha eski commit'dan
    boshladi, "GW11 hali chiqmagan" deb o'ylab, postni takrorladi.

    `ref` aniq ko'rsatilsa, checkout run boshlangan paytdagi eng so'nggi
    commit'ni oladi — oldingi run yozgan holat ko'rinadi.
    """

    def test_every_checkout_takes_the_latest_commit(self):
        files = sorted(WORKFLOWS.glob("*.yml"))
        self.assertTrue(files, "workflow fayllari topilmadi")
        for path in files:
            lines = path.read_text(encoding="utf-8").splitlines()
            for i, line in enumerate(lines):
                if CHECKOUT not in line:
                    continue
                block = "\n".join(lines[i + 1:i + 4])
                with self.subTest(workflow=path.name):
                    self.assertIn(PINNED, block,
                                  f"{path.name}: checkout'da `{PINNED}` yo'q")


if __name__ == "__main__":
    unittest.main()
