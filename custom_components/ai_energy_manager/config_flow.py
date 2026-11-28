import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers import selector
from .providers import MODELS, request
from .discovery import discover

DOMAIN = "ai_energy_manager"
KEYS = ("grid_import","grid_export","grid_power","solar","gas","jacuzzi_temperature","jacuzzi_power","washer_power","airco_power","plug_power","outdoor_temperature","price")
HINTS = {"grid_import":("energy_import","energy_delivered","netafname"),"grid_export":("energy_export","energy_returned","teruglever"),"grid_power":("grid_power","netvermogen","power_delivered"),"solar":("solar_power","pv_power","zonnepanelen"),"gas":("gas_consumption","gas_meter","gasverbruik"),"jacuzzi_temperature":("jacuzzi_temperature","spa_temperature"),"jacuzzi_power":("jacuzzi_power","spa_power"),"washer_power":("washer_power","wasmachine_vermogen"),"airco_power":("airco_power","air_conditioner_power"),"plug_power":("plug_power",),"outdoor_temperature":("outdoor_temperature","buitentemperatuur"),"price":("electricity_price","energieprijs","current_price")}

async def schema(hass, current):
    preferred, devices = await discover(hass)
    fields = {vol.Required("provider",default=current.get("provider","groq")):vol.In(list(MODELS)),
              vol.Optional("api_key"):selector.TextSelector(selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)),
              vol.Optional("model",default=current.get("model","")):str,
              vol.Optional("local_url",default=current.get("local_url","")):str,
              vol.Required("fallback_local",default=current.get("fallback_local",True)):bool,
              vol.Optional("notify_service",default=current.get("notify_service","")):str,
              vol.Optional("price_attribute",default=current.get("price_attribute","prices")):str,
              vol.Optional("jacuzzi_target",default=current.get("jacuzzi_target",32)):vol.Coerce(float)}
    if current.get("approved_script"):
        fields[vol.Optional("approved_script",default=current["approved_script"])]=selector.EntitySelector(selector.EntitySelectorConfig(domain="script"))
    else:
        fields[vol.Optional("approved_script")]=selector.EntitySelector(selector.EntitySelectorConfig(domain="script"))
    fields[vol.Optional("plugs",default=current.get("plugs",devices))]=selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor",multiple=True))
    for k in KEYS:
        selected=current.get("sensors",{}).get(k)
        matches=[s.entity_id for s in hass.states.async_all("sensor") if any(h in s.entity_id for h in HINTS[k])]
        candidates=preferred.get(k,[]) or matches
        if not candidates and k=="gas":
            candidates=[s.entity_id for s in hass.states.async_all("sensor") if s.attributes.get("device_class")=="gas"]
        selected=selected or (candidates[0] if len(candidates)==1 else None)
        field=vol.Optional(k,default=selected) if selected else vol.Optional(k)
        fields[field]=selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor"))
    return vol.Schema(fields)

def normalize(values, current):
    result=dict(values)
    result["sensors"]={k:result.pop(k) for k in KEYS if k in result}
    if not result.get("api_key") and result["provider"]==current.get("provider","openai"):
        result["api_key"]=current.get("api_key","")
    if result["provider"]!=current.get("provider","openai") and result.get("model")==current.get("model"):
        result["model"]=""
    if result["provider"]=="groq" and result.get("model") in ("gpt-4.1-mini","llama-3.3-70b-versatile","",None):
        result["model"]=MODELS["groq"]
    return result

async def test(hass, cfg):
    await request(hass,cfg,'Return JSON only: {"advice":"OK","proposals":[]}',{})

class EnergyConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION=1
    async def async_step_user(self,user_input=None):
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")
        errors={}
        if user_input is not None:
            cfg=normalize(user_input,{})
            try:
                await test(self.hass,cfg)
            except Exception:
                errors["base"]="cannot_connect"
            else:
                return self.async_create_entry(title="AI Energy Manager",data=cfg)
        return self.async_show_form(step_id="user",data_schema=await schema(self.hass,{}),errors=errors)
    @staticmethod
    def async_get_options_flow(config_entry):
        return EnergyOptions()

class EnergyOptions(config_entries.OptionsFlow):
    async def async_step_init(self,user_input=None):
        current={**self.config_entry.data,**self.config_entry.options}
        errors={}
        if user_input is not None:
            cfg=normalize(user_input,current)
            try:
                await test(self.hass,cfg)
            except Exception:
                errors["base"]="cannot_connect"
            else:
                return self.async_create_entry(title="",data=cfg)
        return self.async_show_form(step_id="init",data_schema=await schema(self.hass,current),errors=errors)
