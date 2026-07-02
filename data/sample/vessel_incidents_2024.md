# Baltic Sea Vessel Incident and Delay Analysis — 2024

## Summary Statistics

Based on AIS track analysis and VTS incident logs for Finnish waters, January–December 2024:

- **Total vessel arrivals analyzed:** 48,312
- **Arrivals with ETA deviation > 1 hour:** 9,847 (20.4%)
- **Mean ETA deviation (all vessels):** 47 minutes late
- **Most common delay cause:** Weather/sea state (38%), Port congestion (27%), Technical/mechanical (18%), Customs/border control (12%), Other (5%)

---

## Seasonal Delay Patterns

### Winter Quarter (January–March)

Average delay per vessel arrival: 2.3 hours
Primary cause: Ice conditions in the Gulf of Finland and northern Gulf of Bothnia.

Notable events:
- **January 14–19, 2024:** Severe ice event in outer Helsinki approach. All traffic required icebreaker escort for 6 days. 847 vessel arrivals affected. Average additional delay: 4.1 hours.
- **February 2024:** Ice class TR restrictions in effect for all approaches north of 63°N for 22 consecutive days.
- **March 11, 2024:** M/V Atle Maersk (CMA CGM, 4,500 TEU) grounded on ice ridge in Vuosaari outer fairway. No cargo loss, minor hull damage. Fairway closed 8 hours. 23 vessels diverted.

### Spring Quarter (April–June)

Average delay: 31 minutes
Ice conditions typically clear by mid-April. Increased leisure craft traffic in Archipelago Sea creates minor fairway congestion from May.

### Summer Quarter (July–September)

Average delay: 22 minutes (lowest of the year)
Ferry schedule adherence improves significantly. Notable:
- Viking XPRS: 91.2% on-time performance Helsinki–Tallinn
- Tallink Silja Star: 88.7% on-time performance Helsinki–Stockholm route

### Autumn Quarter (October–December)

Average delay: 1.1 hours
Storm events (Beaufort 7–9) in November–December cause recurring delays on the Helsinki–Tallinn corridor. Significant wave height > 3.5 m suspends all passenger ferry departures.

---

## Vessel Type Delay Analysis

| Vessel Type | Mean Delay (min) | On-Time % | Primary Delay Cause |
|-------------|------------------|-----------|---------------------|
| Container | 51 | 74.3% | Port congestion |
| Passenger Ferry | 18 | 88.1% | Weather |
| RoRo Cargo | 34 | 81.2% | Berth availability |
| Tanker | 67 | 69.4% | Inspection/customs |
| Bulk Carrier | 89 | 64.7% | Berth congestion (Q4) |
| General Cargo | 72 | 71.0% | Mixed |

**Key insight:** Bulk carriers show the highest delay variability, driven by Q4 forest product export peaks at Rauma and Kotka. Berth assignment queues reach 6+ hours for some vessel classes during October–November.

---

## High-Impact Incidents

### M/V Nordic Pearl — Engine Failure, Gulf of Finland (March 3, 2024)

Vessel: 12,000 DWT general cargo, Bahamas flag
Position at failure: 60°02'N, 025°48'E (22 NM east of Helsinki)
Cause: Main engine blackout due to fuel system contamination

Response timeline:
- 09:14: Vessel reports loss of propulsion to Fintraffic VTS on VHF Ch 71
- 09:22: VTS issues Navigational Warning NAVTEX FI (Oulu) for drifting vessel
- 09:45: Tug Herkules dispatched from Helsinki
- 11:30: Tug line connected, vessel under tow
- 14:15: Vessel secured at Länsisatama (West Harbour) anchorage

Vessels affected: 6 inbound vessels held at waypoint HELSINKI for 2.5 hours.

### Fuel Spill — M/T Neste Pilot, Naantali (July 18, 2024)

A minor bunkering incident during fuel transfer at Naantali refinery terminal released approximately 200 litres of MGO into Naantali sound. Finnish Environment Institute (SYKE) dispatched oil response vessel. Area contained within 4 hours. No significant ecological impact. Vessel fined €45,000 under Environmental Protection Act.

---

## ETA Prediction Accuracy — Model Comparison

Analysis of three ETA prediction approaches on 2024 dataset (6-hour prediction horizon):

| Model | MAE (minutes) | RMSE (minutes) | Coverage |
|-------|--------------|----------------|----------|
| Kinematic only | 68 | 112 | 100% |
| Kinematic + Historical | 41 | 78 | 100% |
| Full pipeline (+ weather) | 29 | 54 | 97.3% |

The 2.7% coverage gap in the full pipeline occurs when weather forecast data is unavailable for the route segment. The system falls back to kinematic + historical in these cases.

Largest error cases: vessels that made unscheduled stops (bunkering, crew change) not detectable from AIS data alone. Incorporating PortNet voyage plan data reduced these outliers by 34%.
