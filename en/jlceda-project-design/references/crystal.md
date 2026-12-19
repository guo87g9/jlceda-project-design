# Crystal placement, ground guards and length control

## Research only when the circuit is present

Use this guide when the project actually uses a crystal, oscillator or related clock, or when reviewing that circuit. Identify the host part and package, real oscillator pins, crystal or clock source, frequency, board stackup and reference net from the project and BOM. Ask only for decisive missing inputs. Do not invent skew thresholds, via pitches, void dimensions or ground patterns.

Once selected, consult the applicable vendor datasheet, hardware guide, errata, evaluation board and crystal vendor documentation. Record links, revisions, pages or figures, applicability and conclusions. Distinguish requirements, recommendations, preferences and engineering judgment. Prioritize explicit requirements for the actual device. Resolve conflicts before committing geometry. Keep specific constraints in this project's rules and revisit device, package or stackup changes.

## Define a protection zone

- Identify terminals such as OSC_IN/OUT, XIN/XOUT or OSCH1/2 from the package and netlist. Give the high-speed oscillator and 32.768 kHz circuit separate zones. Treat an active oscillator, clock output or differential interface under its own termination and routing requirements.
- Check whether the device requires shielding, a dedicated or single-point ground, or a copper void. Verify whether case pads are grounded or NC. Never infer connectivity from pad color or adjacency.
- Place crystal, load capacitors and any series resistor close to oscillator pins on the same side. Orient for short symmetric branches and protect the sensitive input. Keep each load capacitor return short and direct to the required reference. Avoid a long, narrow return around the perimeter.
- Cover the entire path from IC pins through both arms, taps and series parts, crystal body and load capacitors. Extend the zone according to vendor guidance and actual noise sources. Define routing, via and copper exclusions independently on each layer so a routing keepout does not erase a required shield. Check vertical projections and antipads. Keep switching nodes, inductors, gates, PWM, power, RF, USB and memory clocks away.

## Apply on each layer

Mirror the placement rules for a bottom-mounted crystal.

| Check | Two layers | Four, six or more layers |
| --- | --- | --- |
| Component side | Connect both arms and capacitors directly, with a ground perimeter. Move nearby fanout if space is tight. | Same, with a quiet adjacent reference and room away from BGA escapes or high-speed routing. |
| Under the zone | Keep the opposite side clear of unrelated signals, power traces, jumpers, test points and foreign vias. Use continuous quiet ground when permitted. | Project onto every internal layer and the far outer layer. Keep unrelated signals, supply traces and vias out by default. Inspect even behind a ground layer. |
| Copper beneath | Use quiet ground, dedicated local ground or a void as specified. Avoid creating long ground slots. | Prefer an adjacent reference. Connect a local shield at the specified point if required. Restrict voids to the specified area and layers. Keep other traces off split boundaries and power partition edges outside this zone. |
| Perimeter | Surround arms, crystal and capacitors with a ground guard. If multipoint grounding is allowed, stitch ends, corners and both sides of gaps to same-net rear ground. | Where allowed, distribute stitching vias to the specified quiet ground plane. Inspect every traversed plane, antipad and internal plane polarity. Avoid via rows cutting through power or return paths. |

Leave only necessary pin entrances in the guard. Avoid floating sections, narrow necks and unrelated returns using the guard. If a single tie is required, connect the local ground and shield only at that tie. Choose spacing and pitch from device requirements, parasitic budget, aggressor edge rates, stackup and fabrication capabilities. Never copy via counts from an illustration.

## Length tuning and startup

1. Define two **pin-to-crystal terminal paths**. Measure centerlines, including arcs. Record sections across series resistors, via depths and capacitor branches separately. Tabulate L_IN, L_OUT, absolute mismatch, longest stub, signal vias (aim for zero) and the source of any limit. Total net length and appearance are insufficient.
2. Start with placement, rotation, permitted swapping of nonpolar terminals, shortening the long arm and modifying fanout. Check case pads and pin numbering. The two arms are not a tightly coupled differential pair. Avoid extended parallel runs, vias, test stubs and tightly folded meanders. If actual matching requirements remain unmet, add minimal gentle bends or tangent arcs to the shorter arm, then remeasure. With no tolerance specified, report the real difference and parasitics.
3. If one arm has repeated U-turns and the other is straight, compare a shorter placement first. Remove unnecessary serpentine when a short path meets device and parasitic constraints. Check all layers and guard connectivity.
4. For a conventional Pierce circuit, first estimate CL ≈ C1·C2/(C1+C2) + Cstray. Include enabled load capacitors and count pin, track, pad, guard, plane and mutual parasitics only once according to the model. Use vendor methods for ESR, negative resistance or gain margin, drive level and startup time. For low-power LSE assess leakage, flux residue, humidity, switching neighbors and internal capacitor settings. Recalculate after changing shielding, length or footprint.
5. After pouring, provide a component-side detail and aligned views of the protected region on each layer. Include lengths, ground destinations, foreign objects by layer/net/coordinate and unresolved inputs. For prototypes check hot and cold startup, minimum supply, frequency error and interference per vendor guidance. Prefer buffered clock outputs or suitably low-capacitance measurement. DRC does not prove oscillation.
