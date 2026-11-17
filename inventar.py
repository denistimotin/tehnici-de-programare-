
import json
import argparse
from pathlib import Path
from dataclasses import dataclass, asdict

CAI_SUSPECTE = ("\\Temp\\", "\\Roaming\\")
SUSPECTE_ID = {4625, 1102, 7045}



@dataclass
class Proces:
    pid: int
    nume: str
    user: str
    cale: str

    def e_suspect(self):
        return any(c in self.cale for c in CAI_SUSPECTE)



@dataclass
class Eveniment:
    id: int
    nivel: str
    sursa: str
    cont: str
    mesaj: str

    def e_suspect(self):
        return self.id in SUSPECTE_ID or self.nivel == "critical"



def procese_din_json(cale):
    with open(cale, encoding="utf-8") as f:
        return [Proces(**d) for d in json.load(f)]


def evenimente_din_json(cale):
    with open(cale, encoding="utf-8") as f:
        return [Eveniment(**d) for d in json.load(f)]



@dataclass
class Inventar:
    procese: list

    @classmethod
    def din_json(cls, cale):
        with open(cale, encoding="utf-8") as f:
            return cls([Proces(**d) for d in json.load(f)])

    def __len__(self):
        return len(self.procese)

    # B2
    def suspecte(self):
        return [p for p in self.procese if p.e_suspect()]

    def pe_user(self):
        rezultat = {}
        for p in self.procese:
            rezultat.setdefault(p.user, []).append(p.nume)
        return rezultat


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "capturi",
        nargs="?",
        default=str(Path(__file__).parent / "start")
    )
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    folder = Path(args.capturi)

    inv = Inventar.din_json(folder / "procese.json")
    ev = evenimente_din_json(folder / "evenimente.json")

    alarma = [e for e in ev if e.e_suspect()]

    if args.json:
        raport = {
            "procese_suspecte": [
                asdict(p) for p in inv.suspecte()
            ],
            "evenimente_alarma": [
                asdict(e) for e in alarma
            ]
        }

        print(json.dumps(raport, indent=2, ensure_ascii=False))

    else:
        print(f"Procese: {len(inv)} | suspecte: {len(inv.suspecte())}")

        for p in inv.suspecte():
            print(f" [{p.pid}] {p.nume} ({p.user}) {p.cale}")

        print(f"Evenimente: {len(ev)} | alarma: {len(alarma)}")

        for e in alarma:
            print(f" {e.id} [{e.nivel}] {e.cont}: {e.mesaj}")


if __name__ == "__main__":
    main()
