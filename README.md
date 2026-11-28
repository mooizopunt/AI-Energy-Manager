# AI Energy Manager

Experimentele Home Assistant-integratie voor P1, zonnepanelen, gas, jacuzzi, stekkers, wasmachine, airco en dynamische tarieven.

## Installatie
Voeg https://github.com/mooizopunt/AI-Energy-Manager toe als aangepaste HACS-repository (Integratie). Download, herstart Home Assistant en voeg AI Energy Manager toe via Apparaten en diensten. Selecteer de sensoren en vul de OpenAI API-sleutel in. Verwijder eerst een eventuele oude YAML-configuratie van versie 1.0.

De API wordt apart gefactureerd. Alleen geselecteerde meetgegevens en prijsvoorspellingen worden verstuurd. Historie blijft lokaal opgeslagen. Stel optioneel notify.mobile_app_... in. Een optioneel script mag uitsluitend veilige, vooraf gecontroleerde handelingen uitvoeren. Advies is standaard alleen informatief.

Gebruik actie ai_energy_manager.analyze met days: 1, 7 of 30. Dashboard: zie dashboards/energy.yaml. Nog niet getest op een echte HA-installatie. Geen automatische import van oude Recorder-historie.

## 2.0.1 – Automatisch dashboard
Na update en herstart verschijnt AI Energie Manager automatisch in de zijbalk voor beheerders. Open `/ai-energy-manager-live`. Geen YAML nodig. Een eerder handmatig aangemaakt dashboard blijft behouden. Actuele sensorwaarden, advies en analyseknoppen zijn beschikbaar; historische grafieken en gevalideerde besparingen volgen later. Telefoongoedkeuring blijft ongewijzigd.
