# Five design snapshots

Layer order comes from enabled copper and physical stack records. Counts are component objects. Short SHA-256 prefixes identify local PCB snapshots. These are existing designs. The new planner was tested separately on synthetic modules.

| Board | Layers | Objects | Snapshot | Review |
|---|---:|---:|---|---|
| BB90 power | 6 | 253 | 8d144eb85450 | Check all eight rail combinations, shared bottlenecks, backfeed and hot loops |
| BB90 signal | 2 | 80 | eb74fc834014 | Match connectors pin by pin and follow ADC return and decoupling paths |
| WS63 | 2 | 48 | 7617988a7a9c | Check antenna keepout on both faces and measure rail dips during TX |
| BLDC | 4 | 34 | 4001ac52cfeb | RevA Gerber contains GTL, G1, G2 and GBL. Follow gate, commutation and sensing loops |
| Buck200W RevD | 6 | 256 | 8bc34c92d065 | Compare Dec 16 path and hole review with Dec 20 K20 current limit, copper spacing and cost review |

For Buck200W track U201, Q2 and R205, source-to-PGND drop and temperature corners. Record before and after under equal load before claiming a gain. BB90 remains under review. No physical load or production signoff is implied.
