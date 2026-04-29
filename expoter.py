import pandas as pd
import json
from typing import List, Dict, Any

def flatten_for_csv(results: List[Dict[str, Any]]) -> pd.DataFrame:

    all_export = []
    for page in results:
        page_export = {"url_source": page["url"]}
        data = page["data"]
        if "titres" in data:
            page_export["titres"] = "; ".join([f"{t['type']}:{t['texte']}" for t in data["titres"]])
        if "paragraphes" in data:
            page_export["paragraphes"] = "\n".join(data["paragraphes"])
        if "liens" in data:
            page_export["liens_texte"] = "; ".join([l["texte"] for l in data["liens"]])
            page_export["liens_url"] = "; ".join([l["url"] for l in data["liens"]])
        if "images" in data:
            page_export["images"] = "; ".join([img["source"] for img in data["images"]])
        if "texte_complet" in data:
            page_export["texte_complet"] = data["texte_complet"]
        all_export.append(page_export)
    return pd.DataFrame(all_export)

def to_csv_bytes(results: List[Dict[str, Any]]) -> bytes:

    df = flatten_for_csv(results)
    return df.to_csv(index=False).encode('utf-8')

def to_json_bytes(results: List[Dict[str, Any]]) -> bytes:

    return json.dumps(results, indent=2, ensure_ascii=False).encode('utf-8')