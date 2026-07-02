# AIS Data Operations & ETA Prediction — Fintraffic VTS Knowledge Base

## Overview

The Finnish Vessel Traffic Service (VTS), operated by Fintraffic, monitors and manages maritime traffic across Finnish waters including the Gulf of Finland, the Archipelago Sea, and the Gulf of Bothnia. This document covers operational knowledge for AIS-based ETA prediction systems.

---

## AIS Data Fundamentals

### Message Types Used in ETA Prediction

**Position Reports (Type 1, 2, 3):** Transmitted by Class A transponders every 2–10 seconds when moving, or every 3 minutes at anchor. Contains: MMSI, navigational status, rate of turn, speed over ground (SOG), position accuracy, longitude, latitude, course over ground (COG), true heading, and timestamp.

**Extended Class B Reports (Type 18):** Leisure craft and smaller vessels. Transmitted every 30 seconds when underway. Less reliable for commercial ETA prediction due to irregular reporting.

**Voyage Data (Type 5):** Static and voyage-related data. Transmitted every 6 minutes or upon request. Contains: IMO number, call sign, vessel name, ship type, dimensions, draught, destination, and estimated time of arrival (self-reported by crew, often inaccurate).

**Binary Application Messages (Type 8, 14):** Used by Fintraffic VTS to broadcast weather warnings, navigational notices, and traffic advisories to vessels in Finnish waters.

---

## ETA Prediction Pipeline

### Stage 1: Voyage Segmentation

Voyage segmentation is the process of splitting a vessel's continuous AIS track into individual port-to-port trips. Key signals:

- **Speed threshold:** SOG < 0.5 knots for > 30 minutes indicates port dwell
- **Geographic clustering:** Port detection using spatial clustering (DBSCAN) around known berth coordinates
- **Navigational status field:** Status 1 (at anchor), Status 5 (moored), or Status 6 (aground) mark voyage endpoints

Finnish ports use a port polygon radius of 1.5–3.0 nautical miles for standard detection. Deep harbours such as Vuosaari (Helsinki) use tighter 0.8 NM polygons to avoid false positives from vessels at anchorage.

### Stage 2: Route Smoothing

Raw AIS tracks contain noise from GPS errors, signal collisions, and multipath interference. Applied filters:

- **Kalman filter:** Applied to SOG and position for continuous tracks
- **Median filter (window=5):** Removes outlier position jumps > 2 nautical miles in under 60 seconds
- **Douglas-Peucker algorithm:** Reduces track point density while preserving route shape for storage

Vessels transiting the Archipelago Sea (Saaristomeri) produce particularly noisy tracks due to numerous islands causing VHF/AIS signal reflections.

### Stage 3: ETA Estimation

ETA calculation uses a weighted blend of:

1. **Kinematic ETA:** Distance remaining ÷ current SOG. Reliable in open water, degrades in confined fairways.
2. **Historical mean ETA:** Mean transit time for similar vessel type + route combination from past 90 days.
3. **Weather-adjusted ETA:** Applies correction factor from current Beaufort scale wind speed at route waypoints.

The final ETA uses confidence weighting: kinematic (0.5), historical (0.35), weather (0.15). Confidence degrades when SOG variance > 2 knots in the previous 30 minutes.

---

## Finnish Port Profiles

### Port of Helsinki (Vuosaari Harbour)

**LOCODE:** FI HEL
**Type:** Container and RoRo terminal
**Annual throughput:** ~13 million tonnes
**Key fairway:** Vuosaari Fairway — depth 11.0 m, width 150 m
**Typical winter delay:** +2.1 hours average during ice conditions (January–March)
**Pilot boarding area:** 60°08'N, 025°14'E

Common ETA deviation causes at Vuosaari:
- Ice accumulation in the outer fairway requiring icebreaker escort (adds 45–180 min)
- Traffic queuing at the Kruunuvuori narrows during peak hours (08:00–10:00 and 15:00–17:00 local)
- Customs holds for non-EU flagged vessels (average 90-minute processing time)

### Port of Turku

**LOCODE:** FI TKU
**Type:** Passenger (ferry), RoRo, general cargo
**Key operator:** Viking Line, Tallink Silja, Finnlines
**Fairway depth:** 9.0 m (Airisto Fairway)
**Ferry departure frequency:** Turku–Stockholm route, 2 daily departures per operator

ETA characteristics:
- Ferry services have ±8-minute schedule adherence under normal conditions
- Archipelago transit (Airisto–Erstan) averages 1h 45min for Panamax-class ferries
- Pilot compulsory for all vessels > 70 m LOA entering inner harbour

### Port of Rauma

**LOCODE:** FI RAU
**Type:** Forest industry exports (paper, pulp, sawn timber)
**Annual throughput:** ~6.5 million tonnes
**Key vessel type:** Bulk carriers and general cargo, 15,000–35,000 DWT

Rauma speciality:
- Tidal variation negligible (< 40 cm) — depth is constant and predictable
- High seasonal variance: forest export peaks in Q4 (October–December)
- Average waiting time for berth assignment: 4.2 hours in Q4 vs 1.8 hours Q1–Q3

---

## Winter Navigation

### Ice Class Requirements

Finnish-Swedish Ice Class system applies to vessels trading in the Baltic in winter:

| Ice Class | Description | Typical Season |
|-----------|-------------|----------------|
| IA Super  | Can navigate in difficult ice conditions independently | All winter |
| IA        | Can navigate in moderate ice with limited assistance | Dec–Mar |
| IB        | Requires icebreaker assistance in severe ice | Jan–Feb only |
| IC        | Restricted winter trading, requires constant escort | Not recommended |
| II/III    | Not permitted in Finnish ports during ice season without waiver | Prohibited |

Fintraffic VTS issues **Traffic Restrictions** (TR) bulletins when ice conditions require mandatory ice class. These are published via NAVTEX and the Finnish Transport Infrastructure Agency portal.

### Icebreaker Fleet

Fintraffic coordinates with the Finnish icebreaker fleet (operated by Arctia):

- **Polaris** (LNG-powered, 2016): Primary Gulf of Finland icebreaker
- **Fennica**: Gulf of Bothnia operations
- **Nordica**: Offshore and heavy ice operations
- **Kontio / Otso**: Secondary icebreakers for archipelago routes

Average icebreaker escort wait time in severe ice: 3.5 hours. ETA systems must add this buffer when ice class TR is active.

---

## Data Quality and Edge Cases

### Common AIS Data Quality Issues

**Spoofing and ghost vessels:** Some vessels transmit incorrect position data. Detection heuristics:
- SOG > 50 knots (physically impossible for commercial vessels)
- Position jumps > 50 NM in < 5 minutes
- MMSI number repeated across multiple simultaneous positions

**Signal gaps:** In the Gulf of Bothnia north of latitude 65°N, terrestrial AIS coverage drops. Satellite AIS (S-AIS) from providers such as Orbcomm or Spire is required for continuous tracking.

**Draught inconsistency:** Self-reported draught in Type 5 messages is crew-entered and often outdated. Cross-reference with Port State Control records where available.

### Recommended Data Validation Steps

1. Filter MMSI values outside valid maritime range (200000000–775999999)
2. Remove duplicate MMSI records within 10-second windows (keep highest position accuracy flag)
3. Flag SOG > 35 knots as anomalous for vessels > 100 m LOA
4. Validate position within Finnish EEZ bounding box: lat [59.5, 70.1], lon [19.0, 31.6]
