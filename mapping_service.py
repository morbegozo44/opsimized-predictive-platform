import json
from pathlib import Path
from models.company_profile import CompanyProfile, to_json

PROFILES_DIR = Path("data/company_profiles")
PROFILES_DIR.mkdir(parents=True, exist_ok=True)

def list_profiles():
    return sorted([p.stem for p in PROFILES_DIR.glob("*.json")])

def load_profile(name: str) -> CompanyProfile:
    path = PROFILES_DIR / f"{name}.json"
    if not path.exists():
        return CompanyProfile(name=name)
    obj = json.loads(path.read_text(encoding="utf-8"))
    return CompanyProfile(
        name=obj.get("name", name),
        mapping=obj.get("mapping", {}),
        variable_definitions=obj.get("variable_definitions", {}),
        assumptions=obj.get("assumptions", {}),
    )

def save_profile(profile: CompanyProfile):
    path = PROFILES_DIR / f"{profile.name}.json"
    path.write_text(json.dumps(to_json(profile), indent=2), encoding="utf-8")
