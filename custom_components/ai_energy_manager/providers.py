import json
from urllib.parse import urlsplit
from homeassistant.helpers.aiohttp_client import async_get_clientsession

MODELS = {"openai":"gpt-4.1-mini","groq":"openai/gpt-oss-120b","gemini":"gemini-2.5-flash","openrouter":"openrouter/free","claude":"claude-haiku-4-5","deepseek":"deepseek-chat","ollama":"llama3.2","lmstudio":"","none":""}
URLS = {"openai":"https://api.openai.com/v1","groq":"https://api.groq.com/openai/v1","gemini":"https://generativelanguage.googleapis.com/v1beta/openai","openrouter":"https://openrouter.ai/api/v1","deepseek":"https://api.deepseek.com/v1","claude":"https://api.anthropic.com/v1"}

class ProviderError(RuntimeError):
    pass

async def request(hass, cfg, prompt, payload):
    provider = cfg.get("provider","openai")
    if provider == "none":
        return local_analysis(payload)
    model = cfg.get("model") or MODELS[provider]
    if provider == "groq" and model in ("llama-3.3-70b-versatile","gpt-4.1-mini"):
        model = MODELS[provider]
    key = cfg.get("api_key","")
    base = URLS.get(provider)
    if provider in ("ollama","lmstudio"):
        base = cfg.get("local_url") or ("http://localhost:11434/v1" if provider=="ollama" else "http://localhost:1234/v1")
        parsed = urlsplit(base)
        if parsed.scheme not in ("http","https") or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
            raise ProviderError("Ongeldig lokaal endpoint")
    elif not key:
        raise ProviderError("API-sleutel ontbreekt")
    if not model:
        raise ProviderError("Model ontbreekt")
    message = json.dumps(payload,default=str)
    headers = {"Authorization":"Bearer "+key} if key else {}
    if provider == "claude":
        headers = {"x-api-key":key,"anthropic-version":"2023-06-01"}
        body = {"model":model,"system":prompt,"messages":[{"role":"user","content":message}],"max_tokens":2500}
        url = base+"/messages"
    else:
        body = {"model":model,"messages":[{"role":"system","content":prompt},{"role":"user","content":message}],"max_tokens":2500}
        url = base.rstrip("/")+"/chat/completions"
    session = async_get_clientsession(hass)
    async with session.post(url,headers=headers,json=body,timeout=90,allow_redirects=False) as response:
        if response.status != 200:
            raise ProviderError(f"{provider} HTTP {response.status}: "+{401:"Authenticatie mislukt",403:"Geen toegang",404:"Model of endpoint niet gevonden",429:"Quota of verzoeklimiet bereikt"}.get(response.status,"Aanvraag mislukt"))
        raw = await response.json()
    content = "".join(x.get("text","") for x in raw["content"] if x.get("type")=="text") if provider=="claude" else raw["choices"][0]["message"]["content"]
    content = content.strip()
    if content.startswith("```"):
        content = content.split("\n",1)[1].rsplit("```",1)[0]
    result = json.loads(content)
    if not isinstance(result,dict) or not isinstance(result.get("advice"),str) or not isinstance(result.get("proposals"),list):
        raise ProviderError("Ongeldig antwoordformaat")
    return result

def local_analysis(payload):
    values = payload.get("current",{}).get("values",{})
    lines = ["Lokale analyse (zonder externe AI)."]
    proposals = []
    def add(title, reason):
        proposals.append({"title":title,"reason":reason,"action":""})
    for key in ("grid_import","grid_export","gas"):
        points = [h["sensors"][key] for h in payload.get("hourly",[]) if key in h["sensors"]]
        unit = values.get(key,{}).get("unit","")
        if len(points)>1 and unit in ("kWh","Wh","m³","m3") and all(p["last"]>=p["first"] and p["min"]>=p["first"] for p in points) and all(b["first"]>=a["last"] for a,b in zip(points,points[1:])):
            lines.append(f"{key}: gemeten meterstijging {points[-1]['last']-points[0]['first']:.2f} {unit} over beschikbare meetperiode.")
    power = values.get("grid_power",{})
    if power.get("unit") in ("W","kW"):
        watts = power["value"]*(1000 if power["unit"]=="kW" else 1)
        lines.append(f"Actueel netvermogen: {watts:.0f} W (controleer tekenconventie).")
        if watts < -300:
            add("Mogelijk zonne-overschot","Controleer of negatief netvermogen teruglevering betekent; plan flexibel verbruik indien bevestigd.")
    if "jacuzzi_temperature" in values:
        t=values["jacuzzi_temperature"]
        if t.get("unit")=="°C" and t["value"]<payload.get("jacuzzi_target_c",32):
            add("Jacuzzi verwarming plannen","Temperatuur ligt onder de ingestelde doelwaarde. Controleer goedkope uren en behoud fabrikantinstellingen voor circulatie en hygiëne.")
    if not values:
        add("Sensoren koppelen","Geen bruikbare actuele meetwaarden gevonden.")
    if not proposals:
        add("Verbruik volgen","Verzamel meer meetgegevens om patronen en besparingen te onderbouwen.")
    lines.append("Geen kostenraming zonder gevalideerde tarieven en meetperiode.")
    return {"advice":"\n".join(lines),"proposals":proposals}
