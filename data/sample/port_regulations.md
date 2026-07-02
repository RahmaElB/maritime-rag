# Finnish Port Entry Requirements & VTS Regulations

## General Vessel Reporting Requirements

All vessels over 300 GT entering Finnish ports must submit a pre-arrival notification at least 24 hours before arrival. Vessels under 300 GT engaged in domestic trade must report at least 2 hours in advance.

### FAL Forms Required

- **FAL Form 1:** General Declaration (vessel, voyage summary)
- **FAL Form 2:** Cargo Declaration (not required for RoRo passenger ferries on scheduled routes)
- **FAL Form 5:** Crew List (EU ships may use electronic crew list via PortNet)
- **FAL Form 7:** Dangerous Goods Declaration (when applicable — IMDG Code compliance required)

### PortNet System

All Finnish ports use PortNet for digital pre-arrival reporting. The system integrates with:
- Customs Finland (Tulli) for cargo clearance
- Finnish Border Guard (Rajavartiolaitos) for crew and passenger immigration
- Finnish Transport and Communications Agency (Traficom) for vessel certificates
- Fintraffic VTS for traffic management

API access: PortNet provides a REST API for automated reporting systems. Authentication via certificate-based mTLS.

---

## VTS Zones and Compulsory Reporting Points

### Gulf of Finland VTS

**Coverage:** 59°35'N to 60°40'N, from the Russian border to the Åland archipelago

Compulsory reporting points (vessels > 500 GT):
1. **TRAFFIC:** Initial call on VHF Ch 71 when entering Finnish territorial waters
2. **PILOT:** When entering/departing pilot boarding station
3. **BERTH:** 30 minutes before arrival at berth

VTS working channels:
- Gulf of Finland: VHF Ch 71
- Archipelago Sea: VHF Ch 67
- Gulf of Bothnia North: VHF Ch 73

### Archipelago Sea Special Regulations

The Archipelago Sea (Saaristomeri / Skärgårdshavet) is a UNESCO Biosphere Reserve. Special restrictions apply:

- **Speed limit:** Maximum 9 knots within 1 NM of the shoreline in designated zones
- **Discharge prohibition:** Zero discharge of any waste within the biosphere reserve boundaries
- **Seasonal restrictions:** Certain fairways closed to vessels > 5000 GT from June 15 to August 15 (peak tourist season)
- **Pilotage:** Compulsory for all foreign vessels and Finnish vessels > 70 m LOA

---

## Dangerous Goods and Hazmat Regulations

### IMDG Code Classes Requiring Pre-Notification

Classes 1 (Explosives), 2.3 (Toxic gases), and 6.1 (Toxic substances) require 72-hour advance notification to both VTS and port authority.

Classes 3 (Flammable liquids) and 8 (Corrosives) in quantities exceeding 1000 kg require 24-hour notification.

### Tank Vessel Regulations (HELCOM MARPOL)

The Baltic Sea is a MARPOL Special Area. Stricter discharge standards apply:
- **Oil:** Zero operational discharge permitted (Annex I)
- **Sewage:** Treated sewage only permitted > 12 NM from nearest land; untreated discharge prohibited (Annex IV)
- **Garbage:** Plastic and regulated garbage: zero discharge throughout Baltic (Annex V)

All Finnish ports provide free waste reception facilities under the Port Reception Facility Directive.

---

## Pilotage

### Compulsory Pilotage Areas

Pilotage is compulsory in Finland for:
- All foreign vessels > 500 GT in pilotage areas
- All vessels > 70 m LOA in the Archipelago Sea
- Vessels carrying > 200 GT of hazardous bulk cargo

**Exemptions:** Masters holding a valid Finnish Pilotage Exemption Certificate (PEC) for the specific fairway.

### Pilot Boarding Arrangements

Vessels should reduce speed to 7–10 knots at pilot boarding position. Pilot ladder must comply with SOLAS V/23. Night boarding requires illumination per SOLAS requirements.

Pilot request must be submitted via PortNet or VHF to VTS at least 4 hours before the estimated boarding time.

Finpilot (Finnpilot Pilotage Ltd) operates 24/7 across all Finnish pilotage areas. Average pilot ETA from boarding request: 45–90 minutes.
