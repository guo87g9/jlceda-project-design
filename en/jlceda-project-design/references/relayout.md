# Drawing-only revision

Export the same full design and assembly variant before and after, independently. Run python -B scripts/check_relayout.py old.enet old.csv new.enet new.csv. Nets can also use ref,pin,net CSV. Use physical pin identifiers and distinguish local scopes. Leave unconnected nets blank. BOM columns are ref,value,footprint,mpn,lcsc,dnp with one electrical component per row including unfitted parts (dnp 1, fitted 0). Verify missing fields first. Use NA only when inapplicable.

Run strictly first. Add --auto N001 N017 only for confirmed automatic renames on both sides. Never alias power, ground, interface or manual labels. Exit 0 means supplied records match, 1 lists differences and 2 means invalid input. Inspect hidden pins, NC flags, ports, reset, supply branches and dense text visually. Recheck original intent, cost, ERC and DRC.
