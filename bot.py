import asyncio
import os
import random
from typing import Optional
from aiohttp import web
import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()
CDL_BOT_TOKEN = os.getenv("CDL_BOT_TOKEN") or os.getenv("DISCORD_TOKEN")

# ==============================================================================
# CURRICULUM DATA (PLAIN-ENGLISH GUIDES, PRACTICE QUESTIONS & LINGO)
# ==============================================================================

PRETRIP_ZONES = {
    "engine": {
        "title": "🔧 Zone 1: Engine Compartment & Front Steering",
        "color": discord.Color.blue(),
        "intro": "Use the magic phrase on every solid part: **\"Securely mounted, not cracked, bent, or broken, no missing nuts or bolts.\"**",
        "items": [
            ("Fluid Levels & Leaks", "• Check **Oil**, **Coolant**, and **Power Steering** levels (between Add/Full). Look under the truck for puddles."),
            ("Belts & Hoses", "• All hoses secure with no bulges, splits, or leaks. Belts tight with **no more than 3/4 inch of play** (no fraying)."),
            ("Alternator & Water Pump", "• Securely mounted, wires tight, belt- or gear-driven with no leaks."),
            ("Steering System", "• **Steering shaft** not bent/twisted, U-joints tight. **Steering gearbox** not leaking. **Pitman arm, drag link, and tie rod** secure with castle nuts and **cotter pins** intact."),
            ("Front Suspension", "• **Spring mounts/hangers** tight, **leaf springs** not shifted or cracked, **U-bolts** tight, **shock absorber** not leaking.")
        ]
    },
    "brakes_tires": {
        "title": "🛞 Zone 2: Tires, Rims & Brake Components",
        "color": discord.Color.orange(),
        "intro": "Examiners listen closely for exact tread depth and brake measurements.",
        "items": [
            ("Tread Depth (Must Know!)", "• **Steer Tires:** Minimum **4/32 inch** tread depth. Never recap/retread tires on steers.\n• **Drive & Trailer Tires:** Minimum **2/32 inch** tread depth."),
            ("Tire Condition & Inflation", "• Check top and sidewalls for cuts, bubbles, or separation. Check duals for debris wedged between tires. Check valve stems/caps and verify pressure with a gauge."),
            ("Rims & Lug Nuts", "• Rims have **no cracks or illegal welds**. All lug nuts present and tight—**no rust trails or shiny threads** (signs of loose lugs). Hub oil seal full and not leaking."),
            ("Brake Hoses & Chambers", "• Air lines/hoses not cracked, worn, or rubbing. Brake chamber securely mounted, clamp tight, no air leaks."),
            ("Slack Adjuster & Drum", "• Pushrod and slack adjuster secure; when brakes are released and pulled by hand, **no more than 1 inch of free play**. Brake linings/pads free of oil/grease and not worn dangerously thin.")
        ]
    },
    "coupling": {
        "title": "🔗 Zone 3: Coupling System (Tractor to Trailer)",
        "color": discord.Color.gold(),
        "intro": "Check from the side, underneath, and behind the cab to prove the trailer is locked in.",
        "items": [
            ("Air & Electrical Lines", "• **Glad hands** (red emergency, blue service) locked with rubber seals intact, no air leaks. **7-way green ABS/light cord** locked in, not dragging on the catwalk or frame."),
            ("Fifth Wheel & Apron", "• **Zero gap** between the upper trailer apron and lower fifth wheel skid plate. Fifth wheel greased and mounted solidly to the platform/frame."),
            ("Locking Jaws & Release Arm", "• Look underneath with a flashlight: **locking jaws wrapped completely around the kingpin shank**. Release handle pushed all the way in (safety latch engaged)."),
            ("Sliding Fifth Wheel & Clearance", "• Locking pins fully engaged, no air leaks. Enough clearance between tractor frame/mudflaps and trailer landing gear so turns won't bind.")
        ]
    },
    "trailer": {
        "title": "🚛 Zone 4: Trailer Body, Landing Gear & Tandems",
        "color": discord.Color.teal(),
        "intro": "Walk all the way around the trailer and check both sides.",
        "items": [
            ("Header Board & Side Walls", "• No holes, loose rivets, or damaged crossmembers underneath. Side panels and doors secure."),
            ("Landing Gear", "• Raised all the way up, crank handle secured in its bracket, support frame not bent, sand shoes intact."),
            ("DOT Reflective Tape & Lights", "• Red/white DOT conspicuity tape clean and intact across sides and rear. Clearance, marker, turn, brake, and **ABS malfunction lamp** (amber on rear left) working."),
            ("Sliding Tandems", "• Tandem release arm locked in place and **all locking pins fully seated** through the rail holes. Mudflaps secure and not rubbing tires."),
            ("Rear Doors & ICC Bumper", "• Door hinges/latches/ties secure. Rear DOT underride bumper solidly attached.")
        ]
    },
    "incab": {
        "title": "🎛️ Zone 5: In-Cab Inspection & Emergency Gear",
        "color": discord.Color.green(),
        "intro": "Do this before starting your air brake check.",
        "items": [
            ("Emergency Equipment", "• **Fire extinguisher** (charged, green needle, pinned, rated 10 B:C for hazmat or 5 B:C non-hazmat), **3 red reflective triangles**, and **spare fuses** (if truck uses fuses)."),
            ("Seatbelt & Mirrors", "• Seatbelt latches/unlatches smoothly, not frayed. Mirrors clean, adjusted to you, brackets tight."),
            ("Windshield, Wipers & Horn", "• Windshield clean with no cracks obstructing view or illegal stickers. Wipers/washers work. **City horn and air horn** both work."),
            ("Heater / Defroster & Gauges", "• Defroster blows warm air onto windshield. Oil pressure, water temp, voltmeter, and primary/secondary air gauges all normal. **ABS light** turns on at key-on and goes back off.")
        ]
    }
}

TRUCKER_LINGO = {
    # --- Equipment & Coupling ---
    "bobtail": "**Bobtail:** Driving a semi-tractor by itself with **no trailer attached**. Careful on wet roads—bobtails have very little weight over the drive tires, so stopping distances are longer.",
    "deadhead": "**Deadhead:** Pulling an **empty trailer** from one location to another to pick up your next load.",
    "fifth wheel": "**Fifth Wheel:** The horseshoe-shaped coupling plate mounted on the back of your tractor that locks onto the trailer's kingpin.",
    "kingpin": "**Kingpin:** The heavy steel pin sticking down from the front underside of a trailer that locks into the tractor's fifth wheel jaws.",
    "apron": "**Apron (Upper Coupler Plate):** The flat steel plate under the front nose of a trailer that rests on top of the tractor's fifth wheel when coupled.",
    "high hook": "**High Hook:** Backing under a trailer when the trailer is cranked too high—the kingpin skips over the fifth wheel plate and slams into the back of your cab or frame.",
    "tug test": "**Tug Test:** Gently pulling forward in low gear with the trailer brakes set right after coupling to verify the fifth wheel locking jaws actually grabbed the kingpin.",
    "glad hands": "**Glad Hands:** The metal couplers connecting your tractor's air lines to the trailer (**Red** = Emergency/Supply air, **Blue** = Service/Brake pedal air).",
    "pigtail": "**Pigtail (7-Way Cord):** The thick green or black electrical cable connecting your tractor to the trailer to power marker lights, brake lights, turn signals, and trailer ABS.",
    "catwalk": "**Catwalk:** The metal deck platform behind the tractor cab where you stand to hook up air lines and the electrical pigtail.",
    "landing gear": "**Landing Gear:** The crank-down support legs under the front of a trailer that hold it up when unhooked from a tractor.",
    "sand shoes": "**Sand Shoes:** The wide flat metal feet at the bottom of trailer landing gear legs that keep them from sinking into asphalt or dirt.",
    "dollies": "**Dollies:** Either another name for trailer landing gear legs, or a converter dolly used to connect a second trailer in a doubles/triples set.",
    "tandems": "**Tandems:** The two rear axle sets on your tractor (**drives**) or under the back of your trailer (**trailer tandems**). Sliding trailer tandems moves weight between your drive axles and trailer axles.",
    "spread axle": "**Spread Axle:** A trailer where the two rear axles are spaced 10+ feet apart (common on flatbeds). Allows up to **20,000 lbs per axle** (40,000 lbs total) instead of the 34,000 lb closed-tandem limit.",
    "icc bumper": "**ICC Bumper (DOT Bar):** The heavy steel rear underride guard under the back of a trailer designed to stop cars from sliding underneath in a rear-end crash.",
    "mudflaps": "**Mudflaps (Splash Guards):** Rubber flaps behind your drive and trailer tires required by DOT to stop rocks and road spray from hitting vehicles behind you.",
    "jake brake": "**Jake Brake (Engine Brake):** Uses engine compression to slow the truck down without overheating your wheel brakes on long hills. Turn it **OFF** on icy or slick roads so your drives don't lock up.",
    "governed": "**Governed:** A truck whose top speed is electronically capped in the engine computer (commonly **62–68 MPH** at major fleets).",
    "def": "**DEF (Diesel Exhaust Fluid):** Urea-based fluid injected into the exhaust system of modern diesel trucks to cut emissions. Letting the DEF tank run dry will derate your truck to **5 MPH**.",
    "regen": "**Regen (DPF Regeneration):** High-heat exhaust cleaning cycle that burns trapped soot out of the Diesel Particulate Filter. Sometimes requires parking for 30–45 minutes to run a parked regen.",
    "apu": "**APU (Auxiliary Power Unit):** A small diesel or battery unit mounted on the tractor frame that runs cab heat, A/C, and electrical outlets while parked without idling the main engine.",

    # --- Trailer Types ---
    "dry van": "**Dry Van:** A standard 53-foot enclosed box trailer used for non-temperature-controlled palletized freight.",
    "reefer": "**Reefer:** A refrigerated trailer with its own diesel-powered cooling unit mounted on the nose for temperature-controlled freight.",
    "chute": "**Chute (Air Chute):** The fabric duct running along the ceiling of a reefer trailer that distributes cold air evenly all the way to the rear doors.",
    "bulkhead": "**Bulkhead:** A protective front wall inside a reefer or flatbed trailer that keeps freight from slamming forward and guides return airflow.",
    "flatbed": "**Flatbed:** An open deck trailer with no roof or walls—freight is secured using chains, binders, straps, and tarps.",
    "step deck": "**Step Deck (Drop Deck):** A flatbed trailer with a lower main deck behind the neck, allowing taller freight (up to ~10 ft) without needing over-height permits.",
    "conestoga": "**Conestoga:** A flatbed or step-deck trailer fitted with a sliding accordion-style rolling tarp system so drivers don't have to climb on freight to tarp.",
    "lowboy": "**Lowboy (RGN):** A heavy-haul trailer whose deck sits close to the ground for hauling tall excavators, bulldozers, and heavy machinery.",
    "tanker": "**Tanker:** A cylindrical trailer built to haul bulk liquids, gases, or dry bulk powders—requires a Tanker (**N**) endorsement for large liquid loads.",
    "intermodal": "**Intermodal (Can / Container):** A corrugated shipping container hauled on a skeleton chassis between rail yards, ocean ports, and warehouses.",

    # --- Freight, Docks & Paperwork ---
    "drop and hook": "**Drop & Hook:** Dropping off a loaded or empty trailer at a customer yard and immediately hooking up to a pre-loaded trailer—much faster than waiting at a dock.",
    "live load": "**Live Load / Unload:** Staying hooked to your trailer while warehouse workers load or unload your freight at a dock.",
    "lumper": "**Lumper:** A third-party worker at a warehouse or grocery distribution center hired to load or unload your trailer. Usually paid via a company EFS/Comcheck code—always get a receipt.",
    "detention": "**Detention:** Hourly pay owed to the carrier/driver when a shipper or receiver holds you at a dock past your scheduled appointment window (usually after 2 free hours).",
    "layover": "**Layover:** Extra daily pay when a load cancels or delays overnight and you're stuck waiting 24+ hours for your next dispatch.",
    "tonu": "**TONU (Truck Order Not Used):** Cancellation fee paid when you drive to a shipper to pick up a load and the customer cancels it after you arrive.",
    "bol": "**BOL (Bill of Lading):** Your legal freight contract and shipping receipt showing what you're hauling, piece count, weight, and shipper/receiver signatures. Never leave a dock without it signed.",
    "pod": "**POD (Proof of Delivery):** The signed BOL or delivery receipt handed back by the receiver proving the freight arrived intact—required to get paid.",
    "seal": "**Seal:** A numbered metal or plastic security tag locked through the trailer door latch at the shipper. Never break a seal yourself unless the receiver or your dispatcher authorizes it.",
    "os&d": "**OS&D (Over, Short & Damaged):** Report filed when freight arrives with extra pallets (**Over**), missing pallets (**Short**), or broken goods (**Damaged**).",
    "load lock": "**Load Lock / Load Bar:** An adjustable metal bar braced between trailer walls behind the last pallets to keep freight from shifting backward in transit.",
    "dunnage": "**Dunnage:** Airbags, wood blocks, or cardboard used to fill empty gaps between pallets so freight stays tight and doesn't tip.",
    "blind side": "**Blind-Side Backing:** Backing toward your **right (passenger) side** where you cannot see down the side of the trailer out your window—avoid it whenever a sight-side setup is possible.",
    "sight side": "**Sight-Side Backing:** Backing toward your **left (driver) side** where you can look straight out your window and mirror down the side of the trailer.",
    "goal": "**G.O.A.L. (Get Out And Look):** Stepping out of the cab to walk behind and around your trailer while backing. Never be embarrassed to GOAL—every pro driver does it.",
    "yard dog": "**Yard Dog (Spotter / Hostler):** A terminal tractor with a hydraulic fifth wheel used by yard drivers to shuttle trailers rapidly between docks and parking spots.",

    # --- Compliance, Scales & Logs ---
    "eld": "**ELD (Electronic Logging Device):** The digital logbook wired into your truck's engine computer that automatically tracks driving time, On-Duty time, Off-Duty time, and Sleeper Berth status.",
    "hos": "**HOS (Hours of Service):** Federal FMCSA safety rules limiting how many hours you can drive (**11h**) and work (**14h window / 70h 8-day cycle**) before resting.",
    "personal conveyance": "**Personal Conveyance (PC):** Off-duty driving status used strictly for personal movement (like driving to a restaurant or safe haven after running out of hours)—never to advance a load toward a receiver.",
    "pta": "**PTA (Projected Time of Availability):** The exact date and time you tell dispatch you'll be empty, rested, and ready for your next load.",
    "eta": "**ETA (Estimated Time of Arrival):** When you expect to reach your pickup or delivery—always factor in fuel stops, traffic, and your 30-minute break.",
    "scale ticket": "**Scale Ticket (CAT Scale):** A certified weight slip showing your **Steer**, **Drive**, and **Trailer** axle weights plus **Gross** total (standard US interstate max is **80,000 lbs** gross, **34,000 lbs** per tandem group).",
    "bridge law": "**Bridge Law:** Federal weight formula spacing axle groups apart so heavy trucks don't overload highway bridges (also sets state kingpin-to-rear-axle limits).",
    "ifta": "**IFTA (International Fuel Tax Agreement):** The fuel-tax sticker on your cab that redistributes diesel fuel taxes among the states and provinces based on miles driven in each jurisdiction.",
    "prepass": "**PrePass / Drivewyze:** The transponder or ELD app that gives eligible trucks a green bypass signal so you can stay on the highway past open weigh stations.",
    "dot blitz": "**DOT Blitz (Roadcheck Week):** Annual 72-hour CVSA inspection enforcement event across North America where inspectors check brakes, tires, lights, logs, and hazmat paperwork heavily.",

    # --- CB Radio & Road Slang ---
    "chicken coop": "**Chicken Coop (Scale House):** CB slang for a state DOT weigh station / inspection facility.",
    "bear": "**Bear:** CB slang for a state trooper or highway patrol officer (**Full-Grown Bear** = state trooper, **Bear in the Air** = aircraft speed enforcement).",
    "bear bait": "**Bear Bait:** A speeding vehicle flying past traffic that will likely get pulled over first.",
    "four-wheeler": "**Four-Wheeler:** CB slang for a regular passenger car, pickup, or SUV sharing the highway.",
    "alligator": "**Alligator (Gator):** A large strip of shredded tire tread lying in the road from a blown commercial tire.",
    "zipper": "**Zipper:** The dashed white lane-divider lines on the highway.",
    "granny lane": "**Granny Lane:** The far-right slow lane on a multi-lane highway.",
    "hammer lane": "**Hammer Lane:** The far-left fast/passing lane on a highway.",
    "hammer down": "**Hammer Down:** CB slang for putting the throttle to the floor and rolling at highway speed.",
    "shiny side up": "**Shiny Side Up (Keep the Shiny Side Up & Greasy Side Down):** Classic trucker farewell wishing you a safe trip with the roof up and tires on the pavement.",
    "lot lizard": "**Lot Lizard:** Slang for people soliciting around truck stop parking lots at night—keep your doors locked and curtains drawn.",
    "thermoking": "**Thermo King / Carrier:** The two major brands of refrigerated trailer units—drivers often call a reefer unit by its brand name.",
    "wiggle wagons": "**Wiggle Wagons:** CB slang for double or triple trailers (commonly pulled by LTL carriers like FedEx, UPS, Old Dominion, and XPO).",
    "skateboard": "**Skateboard:** CB slang for a flatbed trailer.",
    "parking lot": "**Parking Lot:** CB slang for a car-hauler semi-trailer loaded with passenger vehicles.",
    "10-4": "**10-4:** Classic CB radio code meaning *\"Message received / Understood / Affirmative.\"*",
    "10-20": "**10-20 (What's your 20?):** CB radio code asking for your current location.",
    "come back": "**Come Back:** CB radio phrase used at the end of a transmission to invite the other driver to reply."
}

ACRONYM_KEYS = {
    "bol", "pod", "eld", "hos", "pta", "eta", "goal", "10-4", "10-20",
    "def", "apu", "os&d", "tonu", "ifta", "icc bumper", "dot blitz"
}

QUIZ_BANK = [
    {
        "category": "Air Brakes",
        "question": "During the applied air brake leak test on a combination vehicle (tractor-trailer), what is the MAXIMUM allowed air pressure loss in 1 minute?",
        "choices": ["2 PSI", "3 PSI", "4 PSI", "6 PSI"],
        "answer": 2,
        "explanation": "For a **combination vehicle**, the maximum applied leak rate is **4 PSI in 1 minute** (3 PSI for a single straight truck). With brakes released (static test), the max is 3 PSI for combinations and 2 PSI for single vehicles."
    },
    {
        "category": "Air Brakes",
        "question": "At what air pressure MUST the low-air pressure warning light and buzzer activate?",
        "choices": ["Before pressure drops below 60 PSI", "Between 20 and 40 PSI", "At 85 PSI", "At 100 PSI"],
        "answer": 0,
        "explanation": "FMCSA rules require the low-air warning device to come on **before pressure falls below 60 PSI** (typically around 55–60 PSI), giving you time to stop safely before spring brakes lock up."
    },
    {
        "category": "Air Brakes",
        "question": "When pumping down air pressure during your in-cab check, between what PSI range should the tractor and trailer spring brake valves pop out?",
        "choices": ["60–80 PSI", "20–45 PSI", "10–15 PSI", "100–120 PSI"],
        "answer": 1,
        "explanation": "The yellow (tractor) and red (trailer) parking brake valves must automatically pop out between **20 and 45 PSI** (often around 20–40 PSI depending on the truck)."
    },
    {
        "category": "General Knowledge",
        "question": "What is the minimum legal tread depth on your front STEER tires?",
        "choices": ["2/32 inch", "4/32 inch", "6/32 inch", "1/32 inch"],
        "answer": 1,
        "explanation": "Front **steer tires** require at least **4/32 inch** of tread depth in every major groove. Drive and trailer tires require at least **2/32 inch**."
    },
    {
        "category": "General Knowledge",
        "question": "How far ahead should you look down the road when driving a commercial vehicle?",
        "choices": ["3 to 5 seconds ahead", "12 to 15 seconds ahead (about 1/4 mile)", "Directly over the hood", "30 seconds ahead"],
        "answer": 1,
        "explanation": "Looking **12 to 15 seconds ahead** (about one block in the city or 1/4 mile on the highway) lets you spot hazards early and avoid sudden lane changes or hard braking."
    },
    {
        "category": "General Knowledge",
        "question": "If you are driving a 60-foot tractor-trailer at 55 MPH under good conditions, how many seconds of following distance should you keep?",
        "choices": ["2 seconds", "4 seconds", "7 seconds", "10 seconds"],
        "answer": 2,
        "explanation": "The rule of thumb is **1 second for every 10 feet of vehicle length** (6 seconds for a 60-ft rig), **plus 1 extra second** if driving over 40 MPH = **7 seconds** minimum (double it in bad weather!)."
    },
    {
        "category": "Combination",
        "question": "When coupling a tractor to a trailer, where should the trailer's front apron be relative to the tractor's fifth wheel?",
        "choices": ["Slightly higher than the fifth wheel", "Slightly lower than the center of the fifth wheel", "Level with the tractor frame rails", "12 inches above the skid plate"],
        "answer": 1,
        "explanation": "The trailer should be low enough that it is raised slightly when the tractor backs underneath it—if the trailer is too high, it can skip over the fifth wheel and smash the back of your cab (**high hook**)."
    },
    {
        "category": "Combination",
        "question": "Why should you NOT use the trailer hand valve (trolley brake) for parking?",
        "choices": ["It drains the windshield washer fluid", "Air pressure can bleed off and let the trailer roll away", "It locks the steer axle", "It turns off the ABS"],
        "answer": 1,
        "explanation": "The trailer hand valve uses service air pressure, which can leak down over time. Always use the **yellow and red spring parking brake valves** to park."
    },
    {
        "category": "Hazmat",
        "question": "At what total weight of Table 2 hazardous materials (like Class 3 Flammable Liquid or Class 8 Corrosive) must you display placards?",
        "choices": ["Any quantity (1 lb or more)", "1,001 lbs or more aggregate gross weight", "5,000 lbs or more", "10,000 lbs or more"],
        "answer": 1,
        "explanation": "**Table 2** hazmat materials require placards once the aggregate gross weight hits **1,001 lbs or more**. (**Table 1** materials like Explosives 1.1 or Poison Gas 2.3 require placards for **any quantity**)."
    },
    {
        "category": "Hazmat",
        "question": "Where must your hazardous materials shipping papers be kept while you are driving with your seatbelt on?",
        "choices": ["Locked inside the trailer", "In the sleeper bunk", "Within immediate reach (door pocket or on the seat next to you)", "Inside your wallet"],
        "answer": 2,
        "explanation": "While driving, shipping papers must be **within immediate reach** (driver's door pouch or next to you) so emergency responders can grab them immediately if you are incapacitated."
    },
    {
        "category": "Tanker",
        "question": "What is 'surge' in a smooth-bore liquid tank trailer?",
        "choices": ["Electrical overload in the marker lights", "Forward-and-backward wave movement of liquid when stopping or shifting", "Over-inflation of dual tires", "Turbocharger boost spike"],
        "answer": 1,
        "explanation": "Smooth-bore tanks have no internal baffles, so liquid slams forward when you brake—strong enough to push a stopped truck right into an intersection! Brake smoothly and early."
    }
]


# ==============================================================================
# INTERACTIVE UI COMPONENTS (DROPDOWNS & QUIZ BUTTONS)
# ==============================================================================

class PreTripSelect(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="1. Engine Compartment & Steering", value="engine", emoji="🔧", description="Belts, hoses, fluids, steering linkage, front suspension"),
            discord.SelectOption(label="2. Tires, Rims & Brakes", value="brakes_tires", emoji="🛞", description="4/32 & 2/32 tread depths, lug nuts, chambers, slack adjusters"),
            discord.SelectOption(label="3. Coupling System", value="coupling", emoji="🔗", description="Glad hands, 7-way cord, fifth wheel, locking jaws, kingpin"),
            discord.SelectOption(label="4. Trailer & Tandems", value="trailer", emoji="🚛", description="Landing gear, DOT tape, lights, tandem pins, rear doors"),
            discord.SelectOption(label="5. In-Cab & Emergency Gear", value="incab", emoji="🎛️", description="Fire extinguisher, triangles, fuses, horns, mirrors, ABS light"),
        ]
        super().__init__(placeholder="Choose a vehicle zone to study...", min_values=1, max_values=1, options=options)

    async def callback(self, interaction: discord.Interaction):
        zone = PRETRIP_ZONES[self.values[0]]
        embed = discord.Embed(
            title=zone["title"],
            description=zone["intro"],
            color=zone["color"]
        )
        for field_name, field_val in zone["items"]:
            embed.add_field(name=field_name, value=field_val, inline=False)
        embed.set_footer(text="CDL 101 • Pick another zone from the menu below anytime.")
        await interaction.response.edit_message(embed=embed, view=self.view)


class PreTripView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=300)
        self.add_item(PreTripSelect())


class QuizView(discord.ui.View):
    def __init__(self, question_data: dict, topic_filter: str):
        super().__init__(timeout=180)
        self.q = question_data
        self.topic_filter = topic_filter
        self.answered = False

        labels = ["A", "B", "C", "D"]
        for idx, text in enumerate(self.q["choices"]):
            btn = discord.ui.Button(
                label=f"{labels[idx]}. {text[:70]}",
                style=discord.ButtonStyle.secondary,
                row=idx // 2
            )
            btn.callback = self.make_callback(idx)
            self.add_item(btn)

    def make_callback(self, chosen_idx: int):
        async def callback(interaction: discord.Interaction):
            if self.answered:
                await interaction.response.send_message("You already answered this one! Click **Next Question** below.", ephemeral=True)
                return

            self.answered = True
            correct_idx = self.q["answer"]
            is_right = chosen_idx == correct_idx

            for idx, item in enumerate(self.children):
                if isinstance(item, discord.ui.Button):
                    item.disabled = True
                    if idx == correct_idx:
                        item.style = discord.ButtonStyle.success
                    elif idx == chosen_idx and not is_right:
                        item.style = discord.ButtonStyle.danger

            next_btn = discord.ui.Button(label="Next Question ➡️", style=discord.ButtonStyle.primary, row=2)
            next_btn.callback = self.next_question
            self.add_item(next_btn)

            result_header = "✅ **Correct!**" if is_right else f"❌ **Not quite** — the right answer is **{['A', 'B', 'C', 'D'][correct_idx]}**."
            embed = discord.Embed(
                title=f"📝 CDL Practice Quiz ({self.q['category']})",
                description=f"**Question:** {self.q['question']}\n\n{result_header}\n\n**Why:** {self.q['explanation']}",
                color=discord.Color.green() if is_right else discord.Color.red()
            )
            embed.set_footer(text="CDL 101 • Click Next Question to keep practicing.")
            await interaction.response.edit_message(embed=embed, view=self)

        return callback

    async def next_question(self, interaction: discord.Interaction):
        pool = [q for q in QUIZ_BANK if self.topic_filter == "all" or q["category"].lower() == self.topic_filter.lower()]
        candidates = [q for q in pool if q["question"] != self.q["question"]] or pool
        next_q = random.choice(candidates)

        new_view = QuizView(next_q, self.topic_filter)
        embed = build_quiz_embed(next_q)
        await interaction.response.edit_message(embed=embed, view=new_view)


def build_quiz_embed(q: dict) -> discord.Embed:
    embed = discord.Embed(
        title=f"📝 CDL Practice Quiz ({q['category']})",
        description=f"**{q['question']}**\n\nTap the matching button below:",
        color=discord.Color.blurple()
    )
    embed.set_footer(text="CDL 101 • 80% is required to pass state DMV CDL knowledge tests.")
    return embed


def format_lingo_label(key: str) -> str:
    if key in ACRONYM_KEYS:
        return key.upper()
    return key.title()


# ==============================================================================
# BOT SETUP & SLASH COMMANDS
# ==============================================================================

class CDL101Bot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        try:
            synced = await self.tree.sync()
            print(f"CDL 101 synced {len(synced)} slash command(s).")
        except discord.HTTPException as e:
            if e.status == 429:
                print("⚠️ Shared-IP 429 on command sync. Skipping sync for now.")
            else:
                raise


bot = CDL101Bot()


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} (ID: {bot.user.id})")
    print("CDL 101 Bot is online and ready to help new drivers!")


@bot.tree.command(name="roadmap", description="Step-by-step guide to getting your Class A or Class B CDL from scratch")
async def roadmap(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🎓 How to Get Your CDL — Step-by-Step Roadmap",
        description="Follow these 5 steps in order so you don't waste money or hit DMV delays:",
        color=discord.Color.green()
    )
    embed.add_field(
        name="Step 1: Get Your DOT Medical Card",
        value="Visit a certified DOT medical examiner (listed on the FMCSA National Registry) to get your **Medical Examiner's Certificate (MCSA-5876)**. You need this before taking your permit test.",
        inline=False
    )
    embed.add_field(
        name="Step 2: Study & Pass the CLP Written Tests",
        value="Go to your state DMV and pass **General Knowledge**, **Air Brakes**, and **Combination Vehicles** (for Class A). You need **80% or higher** on each test to earn your **Commercial Learner's Permit (CLP)**.",
        inline=False
    )
    embed.add_field(
        name="Step 3: Complete ELDT Training (Federal Requirement)",
        value="First-time Class A/B drivers (and first-time Hazmat/Passenger/School Bus applicants) must complete **Entry-Level Driver Training (ELDT)** through an FMCSA-registered school or carrier program.",
        inline=False
    )
    embed.add_field(
        name="Step 4: Practice During Your 14-Day CLP Hold",
        value="Federal rules require you to hold your CLP for **at least 14 days** while practicing behind the wheel with a licensed CDL holder in the passenger seat.",
        inline=False
    )
    embed.add_field(
        name="Step 5: Pass the 3-Part State CDL Skills Test",
        value="1️⃣ **Vehicle Inspection (Pre-Trip + Air Brakes)**\n2️⃣ **Basic Control Skills (Backing Maneuvers)**\n3️⃣ **On-Road Driving Test**\n*Tip: Test in a manual transmission if you don't want an **E (Automatic Only)** restriction on your license!*",
        inline=False
    )
    embed.set_footer(text="CDL 101 • Use /quiz to practice DMV questions or /pretrip to learn the walkaround.")
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="airbrakes", description="Simple 5-step guide to the in-cab air brake check & exact PSI pass/fail limits")
async def airbrakes(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🛑 In-Cab Air Brake Check (Pass/Fail Cheat Sheet)",
        description="Do these **5 steps in exact order** and say every PSI number out loud to your examiner:",
        color=discord.Color.red()
    )
    embed.add_field(
        name="1️⃣ Governor Cut-Out Check (Engine Running)",
        value="• Build air pressure until the governor cuts out and you hear the air dryer sneeze—must happen between **120 and 140 PSI**.",
        inline=False
    )
    embed.add_field(
        name="2️⃣ Static Leak Test (Engine OFF, Brakes RELEASED)",
        value="• Turn engine **OFF**, turn key back to **ON/RUN**, and **push IN** both yellow & red brake valves.\n• Wait for gauges to stabilize, then watch for **1 full minute**:\n  • **Combination (Tractor-Trailer):** No more than **3 PSI** loss.\n  • **Single Truck:** No more than **2 PSI** loss.",
        inline=False
    )
    embed.add_field(
        name="3️⃣ Applied Leak Test (Foot Pedal HELD DOWN)",
        value="• Keep engine **OFF** (key ON) and **press & hold the brake pedal** firmly for **1 full minute**:\n  • **Combination (Tractor-Trailer):** No more than **4 PSI** loss.\n  • **Single Truck:** No more than **3 PSI** loss.",
        inline=False
    )
    embed.add_field(
        name="4️⃣ Low-Air Warning Light & Buzzer Test",
        value="• Pump (fan) the brake pedal repeatedly to lower air pressure.\n• The **low-air warning light and buzzer MUST turn on BEFORE dropping below 60 PSI** (typically around 55–60 PSI).",
        inline=False
    )
    embed.add_field(
        name="5️⃣ Emergency Spring Brake Pop-Out Test",
        value="• Keep pumping the brake pedal until air pressure drops further.\n• Both the **yellow (tractor) and red (trailer) knobs MUST pop out automatically between 20 and 45 PSI**.",
        inline=False
    )
    embed.add_field(
        name="⚠️ Top Automatic-Fail Mistakes",
        value="• Forgetting to push IN the yellow/red valves before timing the leak test.\n• Not holding the pedal for a full 60 seconds.\n• Not stating the PSI limits out loud.",
        inline=False
    )
    embed.set_footer(text="CDL 101 • Verify exact wording against your state CDL manual.")
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="pretrip", description="Interactive zone-by-zone guide for your DOT Pre-Trip Inspection")
async def pretrip(interaction: discord.Interaction):
    zone = PRETRIP_ZONES["engine"]
    embed = discord.Embed(
        title=zone["title"],
        description=zone["intro"],
        color=zone["color"]
    )
    for field_name, field_val in zone["items"]:
        embed.add_field(name=field_name, value=field_val, inline=False)
    embed.set_footer(text="CDL 101 • Use the dropdown menu below to switch zones.")
    await interaction.response.send_message(embed=embed, view=PreTripView())


@bot.tree.command(name="quiz", description="Take an interactive CDL practice quiz with instant explanations")
@app_commands.describe(topic="Choose a test section to practice")
@app_commands.choices(topic=[
    app_commands.Choice(name="All Topics (Mixed Practice)", value="all"),
    app_commands.Choice(name="Air Brakes", value="Air Brakes"),
    app_commands.Choice(name="General Knowledge", value="General Knowledge"),
    app_commands.Choice(name="Combination Vehicles", value="Combination"),
    app_commands.Choice(name="Hazmat Endorsement", value="Hazmat"),
    app_commands.Choice(name="Tanker Endorsement", value="Tanker"),
])
async def quiz(interaction: discord.Interaction, topic: Optional[app_commands.Choice[str]] = None):
    selected = topic.value if topic else "all"
    pool = [q for q in QUIZ_BANK if selected == "all" or q["category"].lower() == selected.lower()]
    question_data = random.choice(pool)
    view = QuizView(question_data, selected)
    await interaction.response.send_message(embed=build_quiz_embed(question_data), view=view)


@bot.tree.command(name="hos101", description="Hours of Service (11h / 14h / 30-min break / 70h) explained in plain English")
async def hos101(interaction: discord.Interaction):
    embed = discord.Embed(
        title="⏱️ Hours of Service (HOS) Made Simple",
        description="Think of your ELD as **four separate timers** running at the same time (for property-carrying drivers):",
        color=discord.Color.blue()
    )
    embed.add_field(
        name="1️⃣ The 11-Hour Driving Clock (Wheels Rolling)",
        value="• You can drive up to **11 hours maximum** after taking **10 consecutive hours off-duty/sleeper**.\n• Only **Driving** time subtracts from this clock.",
        inline=False
    )
    embed.add_field(
        name="2️⃣ The 14-Hour Shift Window (Your Workday Egg Timer)",
        value="• The moment you start your day (pre-trip/On-Duty), a **14-hour countdown starts and NEVER stops** (unless you do a qualifying split-sleeper break).\n• Sitting at a shipper dock for 4 hours eats 4 hours of your 14-hour window—leaving you only 10 hours left to drive even though you still have 11 driving hours!",
        inline=False
    )
    embed.add_field(
        name="3️⃣ The Mandatory 30-Minute Break",
        value="• You cannot drive after **8 cumulative hours of driving** without taking at least a **30-minute break**.\n• Good news: Any 30 consecutive minutes in **Off-Duty, Sleeper Berth, or On-Duty (Not Driving)** (like fueling or waiting at a dock) satisfies the break!",
        inline=False
    )
    embed.add_field(
        name="4️⃣ The 70-Hour / 8-Day Cycle & 34-Hour Restart",
        value="• You cannot drive once you hit **70 hours of Driving + On-Duty time** across any **8 consecutive days**.\n• Taking **34 consecutive hours Off-Duty/Sleeper** resets your 70-hour cycle back to zero.",
        inline=False
    )
    embed.set_footer(text="CDL 101 • Once you learn the basics, use RoadCheck's /splitsleeper for 8/2 & 7/3 math!")
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="backing", description="Simple beginner tips for Straight-Line, Offset & Alley Dock backing")
async def backing(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🔄 Backing Basics for New Drivers",
        description="Slow down, breathe, and remember: **nobody gives extra points for backing fast.**",
        color=discord.Color.purple()
    )
    embed.add_field(
        name="1️⃣ The Golden Rule of Steering a Trailer",
        value="• **Bottom-of-the-Wheel Trick:** Put one hand at the **6 o'clock (bottom)** position of the steering wheel. Move your hand **left** → trailer goes **left**. Move your hand **right** → trailer goes **right**.\n• **Chasing the Drift:** If you see too much trailer in your **left mirror**, turn the top of the wheel **left** to push it back straight.",
        inline=False
    )
    embed.add_field(
        name="2️⃣ Small Inputs, Early Corrections",
        value="• Turn the wheel **1/4 to 1/2 turn** at a time—don't crank it full-lock unless you're starting a 90-degree alley dock.\n• A trailer reacts **late**—wait a couple of seconds for the trailer to follow before adding more steering.",
        inline=False
    )
    embed.add_field(
        name="3️⃣ Setup Makes or Breaks the Back",
        value="• **Sight-Side (Driver Side) Always:** Always set up so you back toward your **left (driver) side** where you can lean out the window and see clearly—avoid blind-side backing whenever possible.\n• Pull forward straight at the end of your setup so your tractor and trailer start lined up.",
        inline=False
    )
    embed.add_field(
        name="4️⃣ G.O.A.L. — Get Out And Look",
        value="• Set your brakes, climb down, and walk behind the trailer whenever you aren't 100% sure where your tail or corners are. Even 20-year veterans GOAL every day.",
        inline=False
    )
    embed.set_footer(text="CDL 101 • Practice makes muscle memory—take your time!")
    await interaction.response.send_message(embed=embed)


async def lingo_autocomplete(interaction: discord.Interaction, current: str) -> list[app_commands.Choice[str]]:
    typed = current.strip().lower()
    matches = []

    if not typed or "random".startswith(typed):
        matches.append(app_commands.Choice(name="🎲 Random Term of the Day", value="random"))

    for key in sorted(TRUCKER_LINGO.keys()):
        if not typed or typed in key or typed in TRUCKER_LINGO[key].lower():
            matches.append(app_commands.Choice(name=format_lingo_label(key), value=key))
        if len(matches) >= 25:
            break
    return matches


@bot.tree.command(name="lingo", description="Look up 75+ trucking, dock, equipment, and CB terms new drivers hear on the road")
@app_commands.describe(term="Start typing any trucking term (or pick Random Term of the Day)")
@app_commands.autocomplete(term=lingo_autocomplete)
async def lingo(interaction: discord.Interaction, term: str):
    cleaned = term.strip().lower()

    if cleaned == "random":
        chosen_key = random.choice(list(TRUCKER_LINGO.keys()))
        definition = TRUCKER_LINGO[chosen_key]
    else:
        definition = TRUCKER_LINGO.get(cleaned)
        if not definition:
            for key, val in TRUCKER_LINGO.items():
                if cleaned in key:
                    definition = val
                    break

    if not definition:
        sample_terms = ", ".join(f"`{k}`" for k in random.sample(list(TRUCKER_LINGO.keys()), 8))
        await interaction.response.send_message(
            f"❓ I don't have **{term}** in the dictionary yet! Try typing a term in autocomplete (like {sample_terms}) or choose **Random Term of the Day**.",
            ephemeral=True
        )
        return

    embed = discord.Embed(
        title="📖 Rookie Trucker Dictionary",
        description=definition,
        color=discord.Color.gold()
    )
    embed.set_footer(text=f"CDL 101 • {len(TRUCKER_LINGO)} terms loaded — start typing in /lingo to search!")
    await interaction.response.send_message(embed=embed)


# ==============================================================================
# RENDER HEALTH-CHECK SERVER & ENTRYPOINT
# ==============================================================================

async def handle_health(request):
    return web.Response(text="CDL 101 Bot is alive!", status=200)


async def start_web_server():
    app = web.Application()
    app.router.add_get("/", handle_health)
    app.router.add_get("/health", handle_health)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.getenv("PORT", 10000))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()
    print(f"CDL 101 health-check web server listening on port {port}")


async def main():
    if not CDL_BOT_TOKEN:
        raise RuntimeError("Missing CDL_BOT_TOKEN (or DISCORD_TOKEN) environment variable.")
    await start_web_server()
    async with bot:
        await bot.start(CDL_BOT_TOKEN)


if __name__ == "__main__":
    asyncio.run(main())
