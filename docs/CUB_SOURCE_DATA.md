# J-3 Cub geometry: sourced values (for the R2 replacement model)

Values only, paraphrased, each with its source. The scans stay local in `reference/private/` (gitignored).
Where the two Piper manuals disagree, the J3C-65 owner's manual wins for our airplane (C85-12 update of a J3C-65).
Anything not listed here is still missing; see the end.

| Value | Figure | Source |
|---|---|---|
| Wing span | 35 ft 2-1/2 in | J3C-65 owner's manual p.11; Cub Trainer service manual p.vi |
| Wing chord (constant) | 5 ft 3 in (63 in) | both; Piper J3-50 skeleton drawing |
| Wing area incl. ailerons | 178.5 sq ft; aspect ratio 6.96 | both |
| Airfoil | USA-35B; coordinates in `reference/private/usa35b_lednicer.dat` (UIUC). Max thickness 11.6% at 30% chord (checked); the sheet's stated camber does not match its own points (computed 3.2% at 30%) | Piper manuals; UIUC database |
| Wing root incidence | 2 deg (owner's manual p.11); the J3-50 drawing legend appears to read 2-1/2 deg but the scan is too blurry to trust | owner's manual |
| Dihedral check | string tip to tip over the front spar: 2-3/8 in vertical at the front edge of the center section (later models); 4-1/4 in measured from the fuselage front-spar fitting (earlier models) | Service manual p.3 |
| Washout | rear spar "dihedral" set with a 3/8 in spacer on a 30 in level at the rib by the aileron's outer end. Derived angle about 0.7 deg (atan 0.375/30); not stated in degrees by Piper | Service manual p.3 |
| Overall length | 22 ft 4-1/2 in with engine (J3C-65); 22 ft 2-3/4 in (Cub Trainer J3, 1941) | owner's manual p.11; service manual p.vi |
| Overall height | 6 ft 8 in; wing upper surface above ground 6 ft 8 in level, 6 ft 5-1/2 in in the three-point attitude; cockpit height 46 in | owner's manual; service manual p.vi |
| Wheel tread | 71 in static; tires 8.00 x 4; tailwheel 2.00 x 6 | both |
| Wing leading edge to axle centerline | 2-1/2 in | both |
| Axle centerline to tail post | 15 ft 7-1/2 in | both |
| Stabilizer | span 9 ft 6 in (half 57 in); area 15.1 sq ft (two sides; 14.65 in the Trainer manual) | owner's manual; J3-50 drawing |
| Elevator area | 11.7 sq ft (Trainer manual 10.64) | both |
| Fin / rudder | fin 4.7 sq ft (Trainer 4.02); rudder 6.55 sq ft, 4 ft 5-7/8 in high | both |
| Ailerons | chord 13-1/4 in; span 8 ft 6-1/8 in; 9.6 sq ft each | both |
| Fuselage | firewall 21-7/8 x 28-7/8 in; instrument panel 26 in (owner's) / 27-1/2 in (Trainer); fuselage frontal area 9.9 sq ft | both |
| Seats | front 14 in wide (Trainer 13-1/2), rear 24 in (Trainer 19-1/2); heights above floor 8-1/2 / 8 in (Trainer 7-3/4 / 8-1/8); backs 21 / 18-1/2 in; seat back to stick 16-1/2 / 15 in; stick grip 22 in above floor (Trainer 19-1/2 front, 21-1/2 rear); seat back to pedals 34 / 36 in (Trainer 38 / 39) | both |
| Baggage | 25 in wide, 11 in breadth, 13 in deep (Trainer 10), 20 lb | both |
| Control travel | elevator 34 deg up, 29 down; stabilizer 2.5 up, 4 down; aileron 18 up and down (rudder per the data sheet rows I have not extracted) | FAA TCDS A-691 rev 34 |
| Datum; leveling | wing leading edge; top longeron between the seats | TCDS A-691 |
| C85-12 engine | length 32-23/64 in, height 28-3/4 in, width 31-1/2 in, four 3/8 in mount bolts, bore 4-1/16, stroke 3-5/8, 188 cu in, CG 4-19/32 in ahead of the crankcase rear face and 1-11/32 in below the crankshaft centerline, 167.56 lb | Continental C75/C85/C90/O-200 overhaul manual, Tables I, III, IV, XVI |
| Structure layout | tube frame, wing ribs, struts, gear, control runs (unscaled pictures) | Parts list figures 1-10 (pp.3, 8, 13, 18, 22, 27, 33, 39, 42, 54); Trainer manual assembly drawings pp.21-29 |

## Still missing (trace from photos, mark approximate, or get a dimensioned drawing)
Fuselage cross-sections by station; cowl outline; wing tip, stabilizer and rudder outlines; strut attachment points
and angles; gear leg geometry; ground attitude angle (the game uses 0.197 rad from the current model, not a manual).
The Cub Trainer manual's assembly drawings (pp.21-29) and the Piper J3-50 skeleton drawing show these outlines but
carry no readable dimensions at the scan quality we have. A higher-resolution scan of the J3-50 drawing would help.
