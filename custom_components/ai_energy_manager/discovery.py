from homeassistant.components.energy import data as energy_data
from homeassistant.components.recorder import get_instance
from homeassistant.components.recorder.statistics import statistics_during_period
from homeassistant.util import dt as dt_util
from datetime import timedelta

async def discover(hass):
    found = {}
    plugs = []
    try:
        manager = await energy_data.async_get_manager(hass)
        prefs = manager.data or {}
        for source in prefs.get("energy_sources", []):
            pairs = []
            if source.get("type") == "grid":
                pairs += [("grid_import", x.get("stat_energy_from")) for x in source.get("flow_from", [])]
                pairs += [("grid_export", x.get("stat_energy_to")) for x in source.get("flow_to", [])]
            elif source.get("type") == "solar":
                pairs.append(("solar", source.get("stat_energy_from")))
            elif source.get("type") == "gas":
                pairs.append(("gas", source.get("stat_energy_from")))
            for key, entity in pairs:
                if entity and hass.states.get(entity):
                    found.setdefault(key, []).append(entity)
        for device in prefs.get("device_consumption", []):
            entity = device.get("stat_consumption")
            if entity and hass.states.get(entity):
                plugs.append(entity)
    except Exception:
        pass
    return {k:list(dict.fromkeys(v)) for k,v in found.items()}, list(dict.fromkeys(plugs))

async def history(hass, sensors, days=7):
    ids = list(set(sensors.values()))
    if not ids:
        return {}
    end = dt_util.utcnow()
    rows = await get_instance(hass).async_add_executor_job(
        statistics_during_period, hass, end-timedelta(days=days), end,
        set(ids), "hour", None, {"mean","sum","state"})
    return {key: [{k:row.get(k) for k in ("start","mean","sum","state")} for row in rows.get(entity, [])] for key,entity in sensors.items()}
