import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers import selector

DOMAIN = "ai_energy_manager"
KEYS = ("grid_import","grid_export","grid_power","solar","gas","jacuzzi_temperature","jacuzzi_power","washer_power","airco_power","plug_power","outdoor_temperature","price")

class EnergyConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")
        if user_input is not None:
            sensors = {k: user_input.pop(k) for k in KEYS if k in user_input}
            user_input["sensors"] = sensors
            return self.async_create_entry(title="AI Energy Manager", data=user_input)
        fields = {vol.Required("api_key"): selector.TextSelector(selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)),
                  vol.Required("model", default="gpt-4.1-mini"): str,
                  vol.Optional("notify_service"): str,
                  vol.Optional("price_attribute", default="prices"): str,
                  vol.Optional("jacuzzi_target", default=32): vol.Coerce(float),
                  vol.Optional("approved_script"): selector.EntitySelector(selector.EntitySelectorConfig(domain="script"))}
        for key in KEYS:
            fields[vol.Optional(key)] = selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor"))
        return self.async_show_form(step_id="user", data_schema=vol.Schema(fields))
