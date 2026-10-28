# -*- coding: utf-8 -*-
sub = "Dual Rating 300kg Single Line or 600kg Double Line Beam Mounted Hoist for Repair Bays and Warehouse Loading"
kws = [
    "PA600 Wire Rope Electric Hoist 220V",
    "600kg Workshop Hoist with Pendant Control",
    "Mini Overhead Hoist for Equipment Repair",
]
sp = """300 kg Single Line, 600 kg Double Line: one machine covers light and heavy lifts by reaving the rope through a snatch block.
1200W Copper Motor: insulated copper windings with cooling fins and thermal cut-out for repeated workshop cycles.
4 mm Wire Rope, 12 m Lift: galvanised rope, forged hook with safety latch, 12 m reach on a single line and 6 m on a double line.
Hardened Gear Set in Aluminium Housing: heat treated gears run in an aluminium alloy case that sheds heat and takes knocks on site.
Upper Limit Emergency Stop: the pendant cuts the lift at the top position so the hook block cannot jam against the housing.
Beam Clamp or Hook Suspension: fits an I-beam clamp or a fixed eye; no trolley or rail is supplied in this listing.
Service: 1 year remote warranty with spare parts shipped from our Hubei warehouse."""

faq = """Q1. Which PA models do you supply?
A1. The PA series runs from PA200 at 100/200 kg up to PA1000 at 500/1000 kg, all at 12 m lift and 220 V 50 Hz. This listing covers the PA600 only; the other models, trolley versions and wireless remote kits are listed separately.

Q2. What does single line and double line mean?
A2. On a single line the PA600 lifts 300 kg over 12 m at 10 m per minute. Reave the rope through a snatch block and it lifts 600 kg over 6 m at 5 m per minute. The snatch block is ordered with the hoist, so tell us the configuration you need before shipment.

Q3. Can it run on 110 V?
A3. Standard supply is 220 V 50 Hz with a Chinese plug. A 110 V 60 Hz version is built to order; confirm voltage, plug type and frequency before the proforma invoice is issued.

Q4. Is a wireless remote included?
A4. No. The standard control is a wired pendant. A separate wireless remote is available for the same models as an accessory and does not change the hoist rating.

Q5. What safety devices are fitted?
A5. Upper limit emergency stop, thermal cut-out on the motor and a hook with safety latch. The hoist is not designed for lifting people and is not rated for continuous production line duty.

Q6. How is it mounted?
A6. By an I-beam clamp or a fixed eye on the structure. This listing is the hoist only; a trolley or rail is not included, and the fixing point must be rated above the working load.

Q7. What is the lead time and how is it packed?
A7. Stock units ship in 1 to 8 days. The PA600 is packed in one carton of about 50 x 28 x 30 cm at about 20 kg gross, confirmed by weighing before dispatch.

Q8. What about warranty and spare parts?
A8. One year remote warranty with spare parts shipped from our Hubei warehouse, plus a paid on-site option through our European service partners. Rope, hooks, pendants and gear parts are stocked."""

comp = """Founded in 2015, our enterprise is a one-stop supplier of manual and electric material handling equipment: electric forklifts, pallet stackers, pallet trucks, stainless steel handling units and custom special-condition equipment, together with a full range of original spare parts. Our lifting range covers wire rope mini hoists from 100 kg to 1000 kg, chain hoists and lever hoists for workshop, warehouse and site use.
With more than ten years of overseas market operation, our business covers Europe, the Middle East and North America. To give buyers local after-sales support, we run independent offices in Hannover, Germany and Parma, Northern Italy, and operate our own spare parts warehouse with an authorised local service network across Europe, so wear parts and on-site maintenance are handled without long waits.
Our in-house team combines European staff with multilingual sales and technical people working in English, German, Italian, Spanish and French, which helps us match regional habits, industry standards and market requirements. Products are supplied with the certificates required for the target market so that clearance and local resale run smoothly. We also build to site conditions, covering structural changes, special materials and matched spare parts, so a buyer can source from one machine to its wear parts in one place."""

detail5 = """The HANXIANG PA600 is a single phase wire rope mini hoist rated 300 kg on a single line and 600 kg when the rope is reaved through a snatch block. It lifts 12 m at 10 m per minute on a single line, or 6 m at 5 m per minute on a double line, draws 1200 W from a 220 V 50 Hz supply and weighs 17.5 kg, so one person can carry it between fixing points.

The drive uses hardened, heat treated gears running in an aluminium alloy housing that sheds heat during repeated lifts and takes knocks on site. The 4 mm galvanised wire rope runs to a forged hook with a safety latch, and the pendant gives the operator control at the load rather than at the motor.

Safety is handled at the top of the travel: an upper limit emergency stop cuts the lift before the hook block reaches the housing, and a thermal cut-out protects the motor during repeated cycles. The hook latch keeps slings and shackles in place while the load is rigged.

Typical work is repair bay lifting, warehouse loading, fit-out and light steel erection, where loads are known and the hoist is moved between fixing points. It is not a personnel hoist and it is not rated for continuous production line duty; for those duties choose a different frame size in the PA range.

This listing covers the PA600 only. The other PA models, trolley versions, wireless remote kits and our stainless steel handling range are listed separately, so specifications are not mixed between products."""

print("subtitle", len(sub), "/128", "nonascii", {c for c in sub if ord(c) > 127})
print("keywords", [len(k) for k in kws], "sum", sum(len(k) for k in kws), "/384")
print("selling", len(sp), "/2000")
print("faq", len(faq))
print("company", len(comp), "/2000")
print("detail5", len(detail5))
for name, t in [("sub", sub), ("sp", sp), ("faq", faq), ("comp", comp), ("detail5", detail5)]:
    bad = sorted({c for c in t if ord(c) > 127})
    if bad:
        print("NONASCII", name, bad)
