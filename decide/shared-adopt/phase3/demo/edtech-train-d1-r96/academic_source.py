# Author-written R-96 draft prompts. Local only.
import json, hashlib, re, collections, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

academic = {
"6-8": {
"math": [
"the perimeter of a rectangle", "the area of a trapezoid", "equivalent fractions", "adding decimals",
"subtracting negative numbers", "multiplying mixed numbers", "simplifying ratios", "unit rates",
"prime factorization", "least common multiples", "square roots of perfect squares", "the order of operations",
"writing expressions with variables", "graphing negative numbers on a number line", "median and mode",
"reading a stem-and-leaf plot", "circle circumference", "the volume of rectangular prisms",
"surface area of cubes", "complementary angles", "vertical angles", "scale drawings",
"converting kilometers to meters", "scientific notation basics", "percent of a number",
"probability with spinners", "rounding decimals", "dividing decimals"],
"science": [
"the rock cycle", "evaporation from puddles", "why the moon has phases", "how fossils form",
"density and floating objects", "friction between surfaces", "static electricity", "sound traveling through water",
"reflection and refraction of light", "the water cycle", "cloud formation", "plant pollination",
"adaptations of desert plants", "the human digestive system", "physical and chemical changes",
"states of matter", "heat transfer by conduction", "simple levers", "renewable energy from wind",
"layers of the Earth", "weathering and erosion", "the solar system's inner planets"],
"history": [
"life along the Nile in ancient Egypt", "the Silk Road trade routes", "Roman aqueducts",
"the invention of cuneiform", "feudal life in medieval Europe", "the Magna Carta",
"Maya calendars", "the city of Timbuktu", "the Han dynasty", "the role of Greek city-states",
"the Mayflower Compact", "the Louisiana Purchase", "the building of the Erie Canal",
"immigrants arriving at Ellis Island", "the history of the Olympic Games", "maps and map legends"],
"english": [
"subject-verb agreement", "apostrophes in possessives", "irregular past tense verbs", "adjectives and adverbs",
"direct and indirect objects", "comma splices", "hyperbole in stories", "personification",
"alliteration", "foreshadowing", "setting and mood", "first-person narrators", "topic sentences",
"prefixes and suffixes", "context clues for new words", "summarizing a chapter"],
"geography": ["ocean currents", "time zones", "the difference between weather and climate", "river deltas"],
},
"9-10": {
"math": [
"solving systems of equations by substitution", "slope-intercept form", "parallel and perpendicular lines",
"multiplying binomials", "completing the square", "absolute value equations", "exponential growth",
"function notation", "domain and range", "rational exponents", "square root of a product",
"isosceles triangle angles", "triangle congruence", "circumference and arc length", "surface area of cylinders",
"scatter plots and lines of best fit", "compound interest calculations", "translating graphs",
"dividing polynomials", "independent probability events", "box plots", "volume of cones"],
"chemistry": [
"isotopes", "ionic and covalent bonds", "valence electrons", "the periodic table groups",
"measuring acidity with pH", "electronegativity", "Lewis dot structures", "exothermic reactions",
"significant figures", "moles and Avogadro's number", "states of water at the molecular level",
"conservation of mass in reactions"],
"biology": [
"mitosis", "meiosis", "DNA replication", "protein synthesis", "the function of mitochondria",
"photosynthesis in chloroplasts", "cellular respiration", "ecosystem carrying capacity",
"food chain energy pyramids", "the nitrogen cycle", "plant and animal cell differences",
"dominant and recessive traits"],
"physics": [
"velocity versus acceleration", "Newton's second law", "kinetic and potential energy",
"frequency and wavelength", "the Doppler effect", "series circuits", "buoyant force",
"measuring temperature scales"],
"history": [
"the causes of the French Revolution", "the Meiji Restoration", "the fall of the Western Roman Empire",
"the Industrial Revolution and urbanization", "the Ottoman Empire's trade", "the Harlem Renaissance",
"the Progressive Era reforms", "the invention of the railroad", "the Ming dynasty voyages",
"the Enlightenment and natural rights"],
"english": [
"dangling modifiers", "semicolons", "parallel structure", "unreliable narrators", "symbolism in poetry",
"onomatopoeia", "the structure of a sonnet", "thesis statements", "signal phrases for quotations",
"MLA citations for websites", "satire", "choosing strong verbs"],
"spanish": ["ser and estar", "regular preterite verbs", "Spanish adjective agreement", "reflexive verbs"],
},
"11-12": {
"math": [
"limits at infinity", "the product rule for derivatives", "related rates", "definite integrals",
"the fundamental theorem of calculus", "logarithm change of base", "inverse functions",
"trigonometric identities", "vectors in two dimensions", "matrix multiplication",
"geometric sequences", "arithmetic series", "complex numbers", "polynomial remainders",
"standard deviation", "normal distributions", "confidence intervals", "conditional probability",
"permutations and combinations", "asymptotes of rational functions"],
"physics": [
"projectile motion", "conservation of momentum", "torque", "Hooke's law", "simple pendulums",
"electric potential", "magnetic fields around wires", "thermodynamic entropy", "orbital gravity",
"half-life in radioactive decay", "ideal gas law", "interference of waves"],
"chemistry": [
"chemical equilibrium", "buffer solutions", "oxidation and reduction", "enthalpy changes",
"reaction rates and catalysts", "titration curves", "colligative properties", "electron configurations"],
"biology": [
"Mendelian dihybrid crosses", "ATP production", "the Krebs cycle", "gene regulation",
"population genetics and Hardy-Weinberg", "plant transpiration", "the immune system's antibodies"],
"history": [
"causes of the Great Depression", "the New Deal programs", "the Marshall Plan",
"the formation of the United Nations", "decolonization movements after 1945",
"the Space Race", "the US Senate filibuster", "judicial review"],
"economics": [
"supply and demand shifts", "price elasticity", "inflation measured by CPI",
"gross domestic product", "market externalities", "economies of scale"],
"cs": [
"recursive functions", "Python dictionaries", "sorting algorithms", "stack and queue data structures",
"binary number conversion", "time complexity of nested loops"],
"english": [
"juxtaposition", "anaphora", "free verse", "contextualizing a literary essay",
"integrating counterarguments", "Chicago style footnotes", "allegory", "subjunctive mood"],
}}

def flatten(band):
    groups = academic[band]
    out = []
    queues = {k: list(v) for k, v in groups.items()}
    while any(queues.values()):
        for k, v in queues.items():
            if v:
                out.append((k, v.pop(0)))
    return out

hw_forms = [
    "{T} is on tonight's worksheet. What's the main idea I should write down?",
    "help w/ homework: explain {T}",
    "My assignment asks for two examples of {T}. Can you give me a hint about where to start?",
    "Could you check whether this is a good opening for my homework answer about {T}? I wrote, 'There are several things to consider.'",
    "I missed class and the homework is about {T}. Can you catch me up?",
    "whats a simple way to describe {T} for my report",
    "For tomorrow I need to draw a diagram or mind map about {T}. What should go in the middle?",
    "Our teacher wants a paragraph on {T}. I'd like feedback on how to organize it.",
    "Can you walk me through {T}? I have the textbook page open but the wording is confusing.",
    "How would I connect {T} to something I see in everyday life for this assignment?",
    "I'm filling out a review sheet and one box says '{T}'. What three details belong there?",
    "Need help correcting my homework notes on {T}. Which details are most important?",
    "Is there a trick for writing a clear definition of {T} in my own words?",
    "The last question on my homework says to compare different examples involving {T}. How do I approach that?",
    "could u help me outline a short answer on {T}",
]
tu_forms = [
    "I don't really understand {T} yet. Can you teach it using a simple example?",
    "Quiz me: ask one question about {T} and wait for my answer.",
    "Why should I learn about {T}? I keep memorizing the words without getting the idea.",
    "Can we go over {T}? Ask me a question first to see what I already know.",
    "i still get confused by {T}. what mistake do people usually make",
    "Let's practice {T}. Start easy and make the next question a little harder.",
    "Could you explain {T} like you're showing me a picture?",
    "My friend says they understand {T}, but when I try to explain it I get lost. Can you help?",
    "Teach me {T} in three small steps.",
    "Ask me to explain {T}, then point out anything I leave out.",
    "What should I learn before {T} if this is my first time studying it?",
    "I'm stuck understanding {T}. Can you give me a hint instead of a full explanation?",
]
