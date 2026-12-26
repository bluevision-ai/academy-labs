"""Write the shop's documents (data/docs/), version 1, for session 04.

Run once from the product folder: python data/_make_docs.py
The documents are SYNTHETIC, written for the course: Larkmoss is not a real shop. The care
guides state things about real plants; every pet-safety line was checked against the ASPCA
Animal Poison Control Center's list of toxic and non-toxic plants (aspca.org), read
2026-12-26, and quotes its finding (data/SOURCES.md has each plant's page). Light and water
advice is ordinary houseplant practice, not checked against a source.
"""
import os
import textwrap

ROOT = os.path.join(os.path.dirname(__file__), "docs")
VET = "If a pet has eaten any of this plant, call your vet."

# --------------------------------------------------------------------------- handbook
HANDBOOK = """\
# Larkmoss customer handbook

Larkmoss is an online shop selling houseplants, pots and a few garden tools. This handbook
holds the rules we work to. Each plant has its own care guide, and each pot and tool its own
product sheet.

## Returns
Unused pots, tools and accessories can be returned within 14 days of delivery for a full
refund. The customer pays the return postage unless the item arrived faulty. To return
something, email us with the order number and the item; we reply with the returns address.
Pack the item so it cannot break on the way back. Live plants cannot be returned for a
change of mind.

## Faulty pots, tools and accessories
A pot, tool or accessory that arrives cracked, broken or not working can be returned within
14 days of delivery. Email us a photo of the fault with the order number. We pay the return
postage, and we send a replacement or a full refund, whichever the customer prefers. This
rule is for pots, tools and accessories; plants that arrive damaged are covered by the next
section.

## Damaged or unhealthy plants
If a plant arrives damaged, email us within 48 hours of delivery with a photo. We send a
replacement or refund the plant, whichever the customer prefers. No need to send it back.
Damage includes snapped stems, crushed leaves, rot, pests, and soil spilled through the box
with the plant loose in it. A few yellow leaves or some leaf drop in the first two weeks is
usually the plant settling into a new home, not damage; its care guide says what is normal.

## The plant guarantee
Every plant is guaranteed for 30 days from delivery. If a plant dies within 30 days although
it was looked after as its care guide says, email us a photo and we send one replacement. The
guarantee does not cover plants kept outdoors, and it gives one replacement per plant.

## Refunds
Refunds go back to the card or account used to pay, within 5 working days of the return
reaching us, or of our reply for a damaged plant. Delivery charges are refunded only when the
whole order is returned because it arrived faulty or damaged.

## Dispatch
Plants are dispatched Monday to Wednesday only, so they never wait in a depot over a weekend.
Pots and tools are dispatched on any weekday. An order placed by 12 noon on a dispatch day
leaves the same day. In freezing weather we may hold plant orders for a few days and email to
say so. We email a tracking link when an order is dispatched.

## Delivery
We deliver to the United Kingdom only.
- Great Britain mainland: 2 to 3 working days after dispatch, £4.95, free on orders over £50.
- Northern Ireland, the Scottish Highlands and the islands: 3 to 5 working days, £7.95.
Our courier leaves a parcel with a neighbour or in a safe place if nobody answers, and leaves
a card saying where.

## Changing or cancelling an order
An order can be changed or cancelled until it is dispatched. Email us with the order number.
Once an order has been dispatched it cannot be changed; unused pots and tools can then be
returned as in the Returns section.

## Gift cards
We sell e-gift cards for £10, £25, £50 and £100. They are sent by email, to the buyer or
straight to the person receiving them, with a message if you like. A gift card is valid for
24 months from the day it is bought and can be spent on anything in the shop except other
gift cards. It cannot be exchanged for cash. If a gift card email goes missing, we can send
it again.

## Gift orders
Any order can be sent as a gift to a different address. Add a gift message at checkout: it
is printed on a card in the parcel, free of charge, and no prices are included. A plant sent
as a gift is covered by the same damage rule and guarantee as any other plant.

## Payment
We take Visa, Mastercard and American Express cards, Apple Pay, Google Pay and PayPal.
Payment is taken when the order is placed. All prices are in pounds sterling and include VAT.
We do not take orders or payments by phone.

## Collection
Orders can be collected free of charge from our nursery in Frome, Somerset, Wednesday to
Saturday, 10am to 4pm. Choose collection at checkout and wait for the email saying the
order is ready. We keep a collection order for 7 days.

## Wholesale
Businesses such as cafés, offices and hotels can apply for a trade account by email, with
the business name and what they would like to order. Trade accounts get 15% off, with a
minimum order of £250.

## Contact
Staff reply to every email within one working day, Monday to Friday.
"""

# --------------------------------------------------------------------------- care guides
# ASPCA toxic principles -> plain words (the signs are ASPCA's, made plain)
OXALATE = ("Its sap holds insoluble calcium oxalate crystals. Chewing it can cause burning "
           "and irritation of the mouth, tongue and lips, heavy drooling, vomiting and "
           "difficulty swallowing.")

# name, latin (as ASPCA prints it, or the trade name), slug, aspca page, toxic?, pet text,
# light, water, problems, size line
PLANTS = [
    ("Swiss cheese plant", "Monstera deliciosa", "swiss-cheese-plant", "swiss-cheese-plant", True, OXALATE,
     "Bright, indirect light. A metre or two from a sunny window is ideal; direct summer sun scorches the leaves.",
     "Water when the top 5 cm of compost is dry, usually once a week in summer and every two to three weeks in winter. Never leave it standing in water.",
     "Leaves without holes: too little light. Yellow lower leaves: too much water. Brown, crispy edges: dry air or underwatering. Give it a moss pole to climb as it grows.",
     "Sold at about 60 cm tall in a 19 cm nursery pot."),
    ("Peace lily", "Spathiphyllum", "peace-lily", "peace-lily", True, OXALATE,
     "Low to medium light; it flowers best in bright, indirect light. Keep it out of direct sun.",
     "Keep the compost lightly moist. It droops dramatically when thirsty and recovers within hours of a drink. Water less in winter.",
     "Brown leaf tips: tap water or dry air; use rainwater or filtered water if you can. No flowers: too little light. Yellow leaves: overwatering.",
     "Sold at about 40 cm tall in a 15 cm nursery pot."),
    ("Snake plant", "Sansevieria trifasciata", "snake-plant", "snake-plant", True,
     "It contains saponins. Eating it can cause nausea, vomiting and diarrhoea.",
     "Anything from low light to bright sun. It grows faster in good light.",
     "Let the compost dry out completely between waterings: every two to three weeks in summer, once a month or less in winter.",
     "Soft, yellow or mushy leaves at the base: rot from overwatering. Cut away the soft parts and let it dry out. Wrinkled leaves: it needs water.",
     "Sold at about 50 cm tall in a 15 cm nursery pot."),
    ("Devil's ivy", "Epipremnum aureum", "devils-ivy", "pothos", True, OXALATE,
     "Medium to bright, indirect light. It tolerates low light, but the leaves lose their gold marbling.",
     "Water when the top few centimetres of compost are dry, about once a week in summer.",
     "Long bare stems: too little light; trim them and it bushes out. Yellow leaves: overwatering. Also sold as golden pothos.",
     "Sold as a trailing plant in a 12 cm nursery pot."),
    ("Heartleaf philodendron", "Philodendron hederaceum", "heartleaf-philodendron", "heartleaf-philodendron", True, OXALATE,
     "Medium, indirect light. It copes with shade better than most trailing plants.",
     "Water when the top 3 cm of compost are dry. Drooping leaves usually mean it is thirsty.",
     "Small leaves on long stems: it wants more light. Yellow leaves: too much water. Pinch the tips to keep it bushy.",
     "Sold as a trailing plant in a 12 cm nursery pot."),
    ("Aloe vera", "Aloe vera", "aloe-vera", "aloe", True,
     "It contains saponins and anthraquinones. Eating it can cause vomiting, lethargy and diarrhoea. The clear gel inside the leaf is considered edible; the rest of the plant is not.",
     "The brightest spot you have, including direct sun on a windowsill.",
     "Water deeply, then let the compost dry out completely: every two to three weeks in summer, hardly at all in winter. Use cactus compost.",
     "Thin, pale, stretched leaves: not enough light. Soft, brown leaves: overwatering.",
     "Sold at about 25 cm tall in a 12 cm nursery pot."),
    ("Jade plant", "Crassula argentea", "jade-plant", "jade-plant", True,
     "Its toxic principle is unknown. Eating it can cause vomiting, depression and loss of coordination.",
     "Bright light with some direct sun. Also sold under the name Crassula ovata.",
     "Let the compost dry out between waterings, every two to three weeks in summer and monthly in winter.",
     "Wrinkled leaves: thirsty. Dropping, soft leaves: too much water. Red leaf edges in sun are normal.",
     "Sold at about 20 cm tall in a 12 cm nursery pot."),
    ("Dumb cane", "Dieffenbachia", "dumb-cane", "dumbcane", True,
     "Its sap holds insoluble calcium oxalate crystals and an enzyme that breaks down protein. Chewing it can cause burning and irritation of the mouth, tongue and lips, heavy drooling, vomiting and difficulty swallowing.",
     "Bright, indirect light. Turn it every few weeks so it grows straight.",
     "Water when the top 3 cm of compost are dry. Keep it away from cold draughts.",
     "Yellow lower leaves: normal as it grows, or too much water. Brown edges: dry air.",
     "Sold at about 50 cm tall in a 15 cm nursery pot."),
    ("English ivy", "Hedera helix", "english-ivy", "english-ivy", True,
     "It contains triterpenoid saponins. Eating it can cause vomiting, stomach pain, drooling and diarrhoea. The leaves are more toxic than the berries.",
     "Bright, indirect light; a cool room suits it.",
     "Keep the compost lightly moist in summer and let the top dry a little in winter.",
     "Fine webbing and speckled leaves: spider mites, which love warm, dry rooms. Rinse the leaves and mist often.",
     "Sold as a trailing plant in a 12 cm nursery pot."),
    ("Madagascar dragon tree", "Dracaena marginata", "dragon-tree", "madagascar-dragon-tree", True,
     "It contains saponins. Eating it can cause vomiting, sometimes with blood, depression, loss of appetite and drooling; cats may show dilated pupils.",
     "Bright, indirect light; it tolerates medium light.",
     "Water when the top half of the compost is dry. It is sensitive to fluoride in tap water.",
     "Brown leaf tips: tap water or dry air. Dropping lower leaves: normal as it grows tall.",
     "Sold at about 80 cm tall in a 17 cm nursery pot."),
    ("Weeping fig", "Ficus benjamina", "weeping-fig", "weeping-fig", True,
     "Its sap contains an enzyme called ficin and a compound called ficusin.",
     "Bright, indirect light, in one place. It dislikes being moved.",
     "Water when the top 3 cm of compost are dry; less in winter.",
     "Sudden leaf drop: a move, a draught or a change of light. Leaf drop in the first two to three weeks in a new home is normal, and new leaves follow.",
     "Sold at about 90 cm tall in a 19 cm nursery pot."),
    ("Chinese evergreen", "Aglaonema modestum", "chinese-evergreen", "chinese-evergreen", True, OXALATE,
     "Low to medium light. The pale, variegated kinds want more light than the dark green ones.",
     "Keep the compost slightly moist, letting the top dry between waterings.",
     "Brown, crispy patches: cold. Keep it above 15°C and away from draughts.",
     "Sold at about 40 cm tall in a 14 cm nursery pot."),
    ("Yucca", "Yucca elephantipes", "yucca", "yucca", True,
     "It contains saponins. Eating it can cause vomiting.",
     "The brightest spot you have; some direct sun is good for it.",
     "Water when the compost is dry most of the way down, about every two weeks in summer and monthly in winter.",
     "Soft trunk: rot from overwatering. Brown leaf tips: dry air, and harmless.",
     "Sold at about 100 cm tall in a 21 cm nursery pot."),
    ("Asparagus fern", "Asparagus densiflorus", "asparagus-fern", "asparagus-fern", True,
     "Its berries can upset the stomach if eaten, causing vomiting, stomach pain or diarrhoea, and touching the plant again and again can cause an allergic skin reaction.",
     "Bright, indirect light.",
     "Keep the compost evenly moist; it does not like to dry out completely.",
     "Yellow, falling needles: too dry or too dark. It is not a true fern.",
     "Sold in a 12 cm nursery pot."),
    ("Cyclamen", "Cyclamen persicum", "cyclamen", "cyclamen", True,
     "It contains terpenoid saponins. Eating it can cause drooling, vomiting and diarrhoea. Eating a large amount of the tuber, the bulb-like root, can cause heart rhythm problems, seizures and death.",
     "Bright, indirect light in a cool room, 10 to 18°C.",
     "Water from below, into the saucer, and never onto the tuber. Let the top of the compost dry between waterings.",
     "Yellow leaves after flowering: it is going dormant. Collapsed stems: warm room or water on the crown.",
     "Sold in flower in a 12 cm nursery pot, from October to March."),
    ("Flamingo flower", "Anthurium scherzeranum", "flamingo-flower", "flamingo-flower", True, OXALATE,
     "Bright, indirect light; it flowers more in good light.",
     "Water when the top 3 cm of compost are dry. It likes humid air.",
     "No flowers: too little light. Brown leaf tips: dry air. Also sold as anthurium.",
     "Sold in flower in a 12 cm nursery pot."),
    ("Kalanchoe", "Kalanchoe blossfeldiana", "kalanchoe", "kalanchoe", True,
     "It contains bufadienolides. Eating it can cause vomiting and diarrhoea, and rarely an abnormal heart rhythm.",
     "Bright light with some direct sun.",
     "Let the compost dry out between waterings; it is a succulent.",
     "Long, leggy stems: not enough light. To flower again it needs short days: about six weeks of fourteen hours of darkness a night.",
     "Sold in flower in a 10 cm nursery pot."),
    ("Begonia", "Begonia rex", "begonia", "begonia", True,
     "It contains soluble calcium oxalates. Eating it can cause vomiting and drooling. The part under the soil is the most toxic.",
     "Bright, indirect light; never direct sun.",
     "Keep the compost lightly moist but never wet. Water the compost, not the leaves.",
     "White powder on the leaves: mildew, from still, damp air. Rotting stems: overwatering.",
     "Sold in a 12 cm nursery pot."),
    ("Arrowhead vine", "Syngonium podophyllum", "arrowhead-vine", "arrow-head-vine", True, OXALATE,
     "Medium to bright, indirect light.",
     "Keep the compost lightly moist in summer; let the top dry in winter.",
     "The leaves change shape as the plant ages, from arrow-shaped to lobed. Trim it to keep the young leaves.",
     "Sold in a 12 cm nursery pot."),
    # ---- non-toxic
    ("Spider plant", "Chlorophytum comosum", "spider-plant", "spider-plant", False, None,
     "Bright, indirect light; it copes with medium light.",
     "Water when the top of the compost is dry, about once a week in summer.",
     "Brown leaf tips: tap water or dry air. Babies on long stems can be potted up to make new plants.",
     "Sold in a 12 cm nursery pot."),
    ("Calathea", "Calathea spp.", "calathea", "calathea", False, None,
     "Medium, indirect light. Direct sun fades and curls the leaves.",
     "Keep the compost evenly moist with rainwater or filtered water; it is sensitive to the minerals in tap water.",
     "Curled leaves: thirsty or dry air. Crispy brown edges: dry air or hard water. The leaves fold up at night, which is normal.",
     "Sold at about 40 cm tall in a 14 cm nursery pot."),
    ("Parlour palm", "Chamaedorea elegans", "parlour-palm", "parlor-palm", False, None,
     "Low to medium, indirect light.",
     "Water when the top 3 cm of compost are dry. Mist it in centrally heated rooms.",
     "Brown leaf tips: dry air. Webbing under the leaves: spider mites.",
     "Sold at about 40 cm tall in a 12 cm nursery pot."),
    ("Boston fern", "Nephrolepis exaltata", "boston-fern", "boston-fern", False, None,
     "Bright, indirect light; a bathroom with a window suits it well.",
     "Keep the compost moist at all times, and mist it often.",
     "Shedding, crispy fronds: the air is too dry or the compost dried out.",
     "Sold in a 14 cm nursery pot."),
    ("Wax plant", "Hoya carnosa", "wax-plant", "wax-plant", False, None,
     "Bright, indirect light, with a little morning sun.",
     "Let the compost dry out between waterings. Water less in winter.",
     "No flowers: not enough light, or the flower spurs were cut. Leave the old flower stalks on: it flowers from them again.",
     "Sold as a trailing plant in a 12 cm nursery pot."),
    ("Cast iron plant", "Aspidistra elatior", "cast-iron-plant", "cast-iron-plant", False, None,
     "Low light; it is one of the few plants that copes with a dim corner.",
     "Water when the top half of the compost is dry. It forgives forgetting.",
     "Brown leaf patches: direct sun. Slow growth is normal.",
     "Sold at about 50 cm tall in a 15 cm nursery pot."),
    ("Areca palm", "Dypsis lutescens", "areca-palm", "areca-palm", False, None,
     "Bright, indirect light.",
     "Keep the compost lightly moist; let the top dry between waterings.",
     "Yellow fronds: too much direct sun or too little water. Brown tips: dry air or hard water.",
     "Sold at about 100 cm tall in a 21 cm nursery pot."),
    ("African violet", "Saintpaulia", "african-violet", "african-violet", False, None,
     "Bright, indirect light; an east-facing window is ideal.",
     "Water from below with water at room temperature. Cold water on the leaves leaves pale spots.",
     "No flowers: not enough light. Rotting leaves at the centre: water in the crown.",
     "Sold in flower in a 9 cm nursery pot."),
    ("Baby rubber plant", "Peperomia obtusifolia", "baby-rubber-plant", "baby-rubber-plant", False, None,
     "Medium to bright, indirect light.",
     "Let the top half of the compost dry between waterings; its thick leaves store water.",
     "Soft stems: overwatering. Leaves dropping: cold or too wet.",
     "Sold in a 12 cm nursery pot."),
    ("Polka dot plant", "Hypoestes phyllostachya", "polka-dot-plant", "polka-dot-plant", False,
     "The ASPCA notes that eating it may cause mild vomiting or diarrhoea.",
     "Bright, indirect light keeps the spots bright.",
     "Keep the compost evenly moist.",
     "Leggy stems: pinch out the tips. Faded spots: too little light.",
     "Sold in a 9 cm nursery pot."),
    ("Christmas cactus", "Schlumbergera bridgesii", "christmas-cactus", "christmas-cactus", False, None,
     "Bright, indirect light. It is a forest cactus and burns in direct summer sun.",
     "Water when the top of the compost is dry, more while it flowers.",
     "Buds dropping: a move or a draught while in bud. To flower it needs cool nights in autumn.",
     "Sold in a 12 cm nursery pot."),
    ("Mosaic vase", "Guzmania musaica", "mosaic-vase", "mosaic-vase", False, None,
     "Bright, indirect light.",
     "Keep a little water in the cup at the centre of the leaves and change it every week or two; keep the compost just moist.",
     "The flower lasts months, then the plant slowly dies and leaves pups at its base, which grow into new plants. This is a bromeliad.",
     "Sold in flower in a 12 cm nursery pot."),
    ("Zebra haworthia", "Haworthia fasciata", "zebra-haworthia", "zebra-haworthia", False, None,
     "Bright light, with a little direct sun.",
     "Let the compost dry out completely between waterings. Use cactus compost.",
     "Red or brown leaves: too much sun. Soft leaves: too much water.",
     "Sold in a 9 cm nursery pot."),
    ("Aluminium plant", "Pilea cadierei", "aluminium-plant", "aluminum-plant", False, None,
     "Bright, indirect light.",
     "Keep the compost lightly moist in summer, drier in winter.",
     "Leggy stems: pinch the tips. It is easy to grow from cuttings.",
     "Sold in a 12 cm nursery pot."),
    ("Moth orchid", "Phalaenopsis", "moth-orchid", "phalaenopsis-orchid", False, None,
     "Bright, indirect light; an east-facing window is ideal.",
     "Water once a week by soaking the pot for ten minutes, then let it drain completely. Grow it in orchid bark, never in compost.",
     "Wrinkled leaves: thirsty or roots rotting. Silver-green roots need water; green roots are wet. After flowering, cut the stem above the second node to flower again.",
     "Sold in flower in a 12 cm clear pot."),
    ("Ponytail palm", "Beaucarnea recurvata", "ponytail-palm", "pony-tail", False, None,
     "The brightest spot you have, with direct sun.",
     "Water when the compost is completely dry; its swollen trunk stores water.",
     "Soft trunk: rot from overwatering. Brown leaf tips are normal. Also called the elephant's foot.",
     "Sold at about 40 cm tall in a 15 cm nursery pot."),
    ("Money tree", "Pachira aquatica", "money-tree", "money-tree", False,
     "The ASPCA notes that eating it may cause nausea, vomiting and loose stools.",
     "Bright, indirect light.",
     "Water when the top 5 cm of compost are dry. Never leave it standing in water.",
     "Yellow leaves: overwatering. Leaf drop: a move or a cold draught.",
     "Sold at about 60 cm tall, with a braided trunk, in a 17 cm nursery pot."),
    ("Venus flytrap", "Dionaea muscipula", "venus-flytrap", "venus-fly-trap", False, None,
     "Full sun: a south-facing windowsill.",
     "Stand the pot in a saucer of rainwater or distilled water and keep it wet. Tap water kills it. Never feed it fertiliser.",
     "Blackened traps: normal as each trap ages, or from triggering it for fun. It rests in winter and needs a cool spot, about 5 to 10°C.",
     "Sold in a 9 cm nursery pot."),
    ("Staghorn fern", "Platycerium alcicorne", "staghorn-fern", "platycerium-alcicorne", False, None,
     "Bright, indirect light.",
     "Soak the root ball once a week in summer, every two to three weeks in winter, and let it drain.",
     "Brown shield fronds at the base are normal: they protect the roots. Do not remove them.",
     "Sold mounted on a 20 cm wooden board."),
]


def care(name, latin, slug, page, toxic, pet, light, water, problems, size):
    if toxic:
        pets = (f"The ASPCA Animal Poison Control Center lists the {name.lower()} "
                f"as toxic to dogs and cats. {pet} Keep it where pets cannot reach it.")
    else:
        pets = (f"The ASPCA Animal Poison Control Center lists the {name.lower()} "
                f"as non-toxic to dogs and cats." + (f" {pet}" if pet else ""))
    return (f"# Care guide: {name}\n\n{name} (*{latin}*). {size}\n\n"
            f"## Light\n{light}\n\n## Watering\n{water}\n\n"
            f"## Common problems\n{problems}\n\n## Pet safety\n{pets} {VET}\n")


# --------------------------------------------------------------------------- product sheets
# slug, title, codes/description, body sections (heading, text)
PRODUCTS = [
    ("terracotta-pots", "Classic terracotta pots",
     [("Sizes and codes", "Five sizes, measured across the top: 9 cm (LM-TC09, £3.50), 12 cm (LM-TC12, £4.50), 15 cm (LM-TC15, £6.00), 19 cm (LM-TC19, £8.50) and 24 cm (LM-TC24, £12.00). Each has a drainage hole."),
      ("Material", "Unglazed clay, fired in Italy. Clay breathes, so compost dries faster than in plastic or glazed pots: good for succulents and cacti, and for anyone who tends to overwater."),
      ("Care", "Frost-resistant but not frost-proof: bring them indoors in winter. White marks on the outside are salts from the water and wipe off with vinegar.")]),
    ("glazed-ceramic-pots", "Glazed ceramic pots",
     [("Sizes, colours and codes", "Three sizes: 12 cm (LM-GC12, £9.00), 15 cm (LM-GC15, £12.00) and 19 cm (LM-GC19, £16.00), each in sage, cream and ink blue. Each has a drainage hole and a matching saucer."),
      ("Material", "Stoneware with a reactive glaze, so every pot's colour varies a little. The glaze is sealed: compost stays moist longer than in terracotta."),
      ("Care", "Indoor use only. Wipe clean with a damp cloth.")]),
    ("self-watering-pot", "Self-watering pot",
     [("Sizes and codes", "Two sizes: 15 cm (LM-SW15, £14.00) and 21 cm (LM-SW21, £19.00). Matt white plastic, made from recycled material."),
      ("How it works", "A reservoir in the base holds up to two weeks of water for a medium plant; a wick draws it up into the compost. A float shows the water level."),
      ("Which plants", "Good for plants that like steady moisture, such as peace lilies, calatheas and ferns. Not for succulents, cacti or orchids.")]),
    ("hanging-planter", "Macramé hanging planter",
     [("Size and code", "LM-HP01, £15.00. Cotton cord, 90 cm long, holds a pot up to 15 cm across and 2 kg in weight."),
      ("Fixing", "Hang it from a ceiling hook fixed into a joist; the hook is not included."),
      ("Care", "Hand wash in cool water and dry flat. Use a pot with a saucer inside so water does not drip through the cord.")]),
    ("concrete-bowl", "Concrete bowl",
     [("Size and code", "LM-CB20, £18.00. 20 cm across and 8 cm deep, with a drainage hole."),
      ("Material", "Hand-cast concrete, sealed inside. Heavy and stable, at 2.4 kg empty."),
      ("Use", "Made for a group of succulents or cacti. Indoors or outdoors; frost-proof.")]),
    ("basket-cover", "Seagrass basket cover",
     [("Sizes and codes", "Two sizes: for a 15 cm pot (LM-SB15, £11.00) and for a 21 cm pot (LM-SB21, £16.00). Woven seagrass with a plastic liner."),
      ("Use", "A cover, not a pot: keep the plant in its nursery pot inside it. Lift the plant out to water it and let it drain before putting it back.")]),
    ("nursery-pots", "Plastic nursery pots, pack of ten",
     [("Sizes and codes", "Packs of ten in 9 cm (LM-NP09, £3.00) or 12 cm (LM-NP12, £4.00). Black, recycled plastic, with drainage holes."),
      ("Use", "For potting up cuttings and spider plant babies, or to keep a plant in inside a decorative pot.")]),
    ("saucers", "Terracotta saucers",
     [("Sizes and codes", "To fit our terracotta pots: 12 cm (LM-TS12, £2.00), 15 cm (LM-TS15, £2.50), 19 cm (LM-TS19, £3.50) and 24 cm (LM-TS24, £4.50)."),
      ("Note", "Unglazed terracotta lets a little water through: stand it on a mat on wooden furniture.")]),
    ("pruning-shears", "Pruning shears",
     [("Code and price", "LM-PS01, £18.00. Bypass blades in carbon steel, 18 cm long, with a safety catch."),
      ("Use", "For stems up to 1.5 cm thick. Bypass blades cut cleanly, like scissors, and do not crush the stem."),
      ("Care", "Wipe the blades after use and oil them now and then. Clean them with rubbing alcohol between plants to avoid spreading disease.")]),
    ("watering-can", "Indoor watering can",
     [("Code and price", "LM-WC01, £22.00. Powder-coated steel, 1 litre, with a long, narrow spout and a removable brass rose."),
      ("Use", "The long spout reaches under leaves to the compost. Use the rose for seedlings."),
      ("Care", "Empty it between uses so it does not rust inside.")]),
    ("plant-mister", "Glass plant mister",
     [("Code and price", "LM-PM01, £12.00. Amber glass, 300 ml, with a brass pump top that gives a fine mist."),
      ("Use", "For plants that like humid air, such as ferns, calatheas and air plants. Mist in the morning so the leaves dry by night. Not for plants with furry leaves, such as African violets.")]),
    ("trowel-set", "Indoor trowel set",
     [("Code and price", "LM-TR03, £16.00. Three tools with ash handles: a narrow trowel, a wide trowel and a small fork."),
      ("Use", "For repotting houseplants. The narrow trowel fills the gaps around a root ball.")]),
    ("moisture-meter", "Moisture meter",
     [("Code and price", "LM-MM01, £9.00. No batteries needed; a 20 cm probe."),
      ("Use", "Push the probe two-thirds of the way into the compost and read the dial from 1 (dry) to 10 (wet). Most houseplants want watering at 3 or 4; succulents at 1."),
      ("Note", "It reads the minerals in the water too, so it is a guide, not an exact measure. Do not leave it in the pot.")]),
    ("liquid-feed", "Houseplant liquid feed",
     [("Code and price", "LM-LF01, £7.50. 500 ml of concentrated feed, balanced for leafy houseplants."),
      ("Use", "Add 5 ml to 1 litre of water, every two weeks from March to September. Do not feed in winter, or a plant that is dry or newly repotted."),
      ("Safety", "Keep it out of reach of children and pets. If swallowed, seek medical advice and show the label.")]),
    ("houseplant-compost", "Peat-free houseplant compost",
     [("Code and price", "LM-HC10, £8.00 for 10 litres."),
      ("What is in it", "Coir, composted bark, perlite and a slow-release feed that lasts about six weeks. Peat-free."),
      ("Use", "For most leafy houseplants. For cacti and succulents use our cactus compost; for orchids, our orchid bark.")]),
    ("cactus-compost", "Cactus and succulent compost",
     [("Code and price", "LM-CC05, £6.50 for 5 litres."),
      ("What is in it", "Coir, grit and pumice, for fast drainage. Peat-free."),
      ("Use", "For cacti, succulents, aloes and haworthias, and the ponytail palm.")]),
    ("orchid-bark", "Orchid bark mix",
     [("Code and price", "LM-OB05, £7.00 for 5 litres."),
      ("What is in it", "Pine bark chips with charcoal and perlite. It lets air reach the roots, which orchids need."),
      ("Use", "For moth orchids and other orchids that grow on trees. Repot every two years, when the bark breaks down.")]),
    ("moss-pole", "Coir moss pole",
     [("Sizes and codes", "Two lengths: 60 cm (LM-MP60, £9.00) and 90 cm (LM-MP90, £12.00). Coir over a bamboo core; two can be joined with the connector supplied."),
      ("Use", "For climbing plants with aerial roots, such as the Swiss cheese plant and philodendrons. Push it into the pot when repotting, tie the stems to it loosely and mist the pole so the roots grip.")]),
    ("gardening-gloves", "Gardening gloves",
     [("Sizes and codes", "Small (LM-GG-S), medium (LM-GG-M) and large (LM-GG-L), £8.00 a pair. Cotton with a nitrile coating on the palm."),
      ("Use", "For repotting and for handling plants whose sap irritates the skin, such as the weeping fig, dumb cane and euphorbias. Machine washable at 30°C.")]),
    ("plant-stand", "Wooden plant stand",
     [("Sizes and codes", "Two heights: 30 cm (LM-ST30, £24.00) and 50 cm (LM-ST50, £29.00). Oiled oak, takes a pot up to 24 cm across."),
      ("Use", "Indoors only. Stand the pot in a saucer: standing water marks oak.")]),
]


def product(slug, title, sections):
    body = "\n\n".join(f"## {h}\n{t}" for h, t in sections)
    return f"# Product sheet: {title}\n\n{body}\n"


def wrap(text):
    """Wrap prose lines at 92 characters; keep headings and list items whole."""
    out = []
    for line in text.split("\n"):
        if line.startswith(("#", "- ")) or not line:
            out.append(line)
        else:
            out.extend(textwrap.wrap(line, 92) or [""])
    return "\n".join(out)


if __name__ == "__main__":
    for sub in ("care", "products"):
        os.makedirs(os.path.join(ROOT, sub), exist_ok=True)
    open(os.path.join(ROOT, "handbook.md"), "w", encoding="utf-8").write(HANDBOOK)
    for p in PLANTS:
        open(os.path.join(ROOT, "care", p[2] + ".md"), "w", encoding="utf-8").write(wrap(care(*p)) + "\n")
    for slug, title, sections in PRODUCTS:
        open(os.path.join(ROOT, "products", slug + ".md"), "w", encoding="utf-8").write(wrap(product(slug, title, sections)) + "\n")
    rows = ["| Plant | ASPCA finding (dogs, cats) | Page |", "|---|---|---|"]
    for p in PLANTS:
        rows.append(f"| {p[0]} (*{p[1]}*) | {'toxic' if p[4] else 'non-toxic'} | "
                    f"https://www.aspca.org/pet-care/animal-poison-control/toxic-and-non-toxic-plants/{p[3]} |")
    open(os.path.join(os.path.dirname(__file__), "SOURCES.md"), "w", encoding="utf-8").write(
        "# Where the care guides' pet-safety lines come from\n\n"
        "Every pet-safety section in `data/docs/care/` was checked on 2026-12-26 against the\n"
        "**ASPCA Animal Poison Control Center**'s list of toxic and non-toxic plants (the American\n"
        "Society for the Prevention of Cruelty to Animals, aspca.org): the toxicity line, the toxic\n"
        "principle and the clinical signs as that page prints them, made plain. Every section ends\n"
        f"with the same line: \"{VET}\"\n\n"
        "Light, watering and problems are ordinary houseplant practice, written for the course and\n"
        "not checked against a source. Larkmoss, its prices, codes, nursery and rules are invented.\n\n"
        + "\n".join(rows) + "\n")
    print(len(PLANTS), "care guides,", len(PRODUCTS), "product sheets, 1 handbook")
