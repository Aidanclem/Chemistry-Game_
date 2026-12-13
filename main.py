
from drafter import *
from dataclasses import dataclass


MOLECULES = [
    {"name": "Water", "formula": "H2O", "h": 2, "c": 0, "o": 1, "n": 0, "bonds": 2, "reward": 5},
    {"name": "Carbon Dioxide", "formula": "CO2", "h": 0, "c": 1, "o": 2, "n": 0, "bonds": 4, "reward": 7},
    {"name": "Ammonia", "formula": "NH3", "h": 3, "c": 0, "o": 0, "n": 1, "bonds": 3, "reward": 7},
    {"name": "Methane", "formula": "CH4", "h": 4, "c": 1, "o": 0, "n": 0, "bonds": 4, "reward": 9},
    {"name": "Oxygen Gas", "formula": "O2", "h": 0, "c": 0, "o": 2, "n": 0, "bonds": 2, "reward": 5},
    {"name": "Ethene", "formula": "C2H4", "h": 4, "c": 2, "o": 0, "n": 0, "bonds": 6, "reward": 10}
]


@dataclass
class State:
    round: int
    score: int
    energy: int
    hydrogen: int
    carbon: int
    oxygen: int
    nitrogen: int
    bonds: int
    message: str
    finished: bool


def reset_bench(state):
    state.hydrogen = 0
    state.carbon = 0
    state.oxygen = 0
    state.nitrogen = 0
    state.bonds = 0


def get_target(state):
    return MOLECULES[state.round]


def render_game(state):
    if state.finished:
        return Page(state, [
            Header("LAB COMPLETE"),
            Header("Final Score: " + str(state.score)),
            "You successfully completed the molecule factory!",
            "Energy remaining: " + str(state.energy),
            " ",
            Button("Play Again", "restart")
        ])

    target = get_target(state)

    return Page(state, [
        Header("MOLECULE FACTORY"),
        "CHEMISTRY LAB // LEVEL " + str(state.round + 1) + " OF " + str(len(MOLECULES)),
        HorizontalRule(),
        Header("Mission: Synthesize " + target["name"]),
        Header(target["formula"]),
        "Build the molecule using your available atoms and bond energy.",
        HorizontalRule(),

        Header("YOUR RESOURCES"),
        "ENERGY: " + str(state.energy),
        "SCORE: " + str(state.score),
        "MOLECULES COMPLETED: " + str(state.round),
        HorizontalRule(),

        Header("ATOM STORAGE"),
        "Hydrogen: " + str(state.hydrogen),
        Button("Collect Hydrogen (-1 energy)", "add_h"),
        "Carbon: " + str(state.carbon),
        Button("Collect Carbon (-1 energy)", "add_c"),
        "Oxygen: " + str(state.oxygen),
        Button("Collect Oxygen (-1 energy)", "add_o"),
        "Nitrogen: " + str(state.nitrogen),
        Button("Collect Nitrogen (-1 energy)", "add_n"),

        HorizontalRule(),
        Header("BONDING STATION"),
        "Current bond order total: " + str(state.bonds),
        Button("Create Single Bond (-1 energy)", "single"),
        Button("Create Double Bond (-2 energy)", "double"),
        Button("Create Triple Bond (-3 energy)", "triple"),

        HorizontalRule(),
        Header("YOUR MOLECULE"),
        "H: " + str(state.hydrogen) +
        " | C: " + str(state.carbon) +
        " | O: " + str(state.oxygen) +
        " | N: " + str(state.nitrogen),
        "Total bond order: " + str(state.bonds),

        HorizontalRule(),
        Header("LAB CONTROLS"),
        Button("Attempt Synthesis", "synthesize"),
        Button("Clear Workbench", "clear_bench"),
        Button("Restart Game", "restart"),

        HorizontalRule(),
        "LAB LOG:",
        state.message
    ])


@route
def index(state: State) -> Page:
    return Page(state, [
        Header("MOLECULE FACTORY"),
        Header("Build. Bond. Survive."),
        "Welcome to the chemistry laboratory.",
        "Your job is to manufacture molecules using atoms and chemical bonds.",
        "Every atom costs energy. Every bond costs energy.",
        "Successful synthesis earns points and restores energy.",
        HorizontalRule(),
        Header("HOW TO PLAY"),
        "1. Collect the atoms needed for the target molecule.",
        "2. Create the required bond order.",
        "3. Attempt synthesis.",
        "4. Earn rewards and advance to the next molecule.",
        "5. Finish all six levels with as much energy as possible.",
        HorizontalRule(),
        "Remember: single bonds count as 1, double bonds as 2, and triple bonds as 3.",
        "This game simplifies bond construction into a total bond-order budget.",
        Button("ENTER LAB", "start")
    ])


@route
def start(state: State) -> Page:
    state.round = 0
    state.score = 0
    state.energy = 25
    state.finished = False
    state.message = "Laboratory initialized. Begin synthesis."
    reset_bench(state)
    return render_game(state)


def collect_atom(state, atom):
    if state.energy < 1:
        state.message = "Not enough energy to collect another atom!"
        return render_game(state)

    state.energy -= 1

    if atom == "h":
        state.hydrogen += 1
    elif atom == "c":
        state.carbon += 1
    elif atom == "o":
        state.oxygen += 1
    elif atom == "n":
        state.nitrogen += 1

    state.message = "Atom collected successfully."
    return render_game(state)


@route
def add_h(state: State) -> Page:
    return collect_atom(state, "h")


@route
def add_c(state: State) -> Page:
    return collect_atom(state, "c")


@route
def add_o(state: State) -> Page:
    return collect_atom(state, "o")


@route
def add_n(state: State) -> Page:
    return collect_atom(state, "n")


def create_bond(state, amount):
    if state.energy < amount:
        state.message = "Insufficient energy for that bond!"
        return render_game(state)

    state.energy -= amount
    state.bonds += amount
    state.message = "Bond created. Bond order increased by " + str(amount) + "."
    return render_game(state)


@route
def single(state: State) -> Page:
    return create_bond(state, 1)


@route
def double(state: State) -> Page:
    return create_bond(state, 2)


@route
def triple(state: State) -> Page:
    return create_bond(state, 3)


@route
def clear_bench(state: State) -> Page:
    reset_bench(state)
    state.message = "Workbench cleared. Collected atoms and bonds were discarded."
    return render_game(state)


@route
def synthesize(state: State) -> Page:
    target = get_target(state)

    correct = (
        state.hydrogen == target["h"] and
        state.carbon == target["c"] and
        state.oxygen == target["o"] and
        state.nitrogen == target["n"] and
        state.bonds == target["bonds"]
    )

    if correct:
        state.score += target["reward"]
        state.energy += target["reward"]
        state.message = (
            "SUCCESS! " + target["name"] +
            " synthesized. +" + str(target["reward"]) + " points and energy."
        )
        state.round += 1
        reset_bench(state)

        if state.round >= len(MOLECULES):
            state.finished = True
            return render_game(state)

    else:
        state.energy = max(0, state.energy - 2)
        state.message = "SYNTHESIS FAILED. Your molecule does not match the target. -2 energy."

    return render_game(state)


@route
def restart(state: State) -> Page:
    state.round = 0
    state.score = 0
    state.energy = 25
    state.finished = False
    state.message = "New laboratory session started."
    reset_bench(state)
    return render_game(state)


start_server(State(
    round=0,
    score=0,
    energy=25,
    hydrogen=0,
    carbon=0,
    oxygen=0,
    nitrogen=0,
    bonds=0,
    message="Ready.",
    finished=False
))
