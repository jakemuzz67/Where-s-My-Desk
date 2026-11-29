"""
Combined PHYS227 Physics, Step-by-Step Calculus & Engineering Applications Site.

Built using ONLY the CISC108/UD Drafter web framework (`drafter`) and Python's
standard library (`math`, `re`, `dataclasses`)—zero external dependencies.
Updated for Week 14 based on Week 13 User Testing feedback:
  - Active page highlighting in the navigation bar
  - Non-editable output cards + separate Student Notes scratchpad
  - Blank default calculus input box that preserves user entries
  - Clean Unicode math formatting & plain-language explanations
  - Undo last log entry & restore previous session inputs
"""

from dataclasses import dataclass
import math
import re
from typing import Any
from drafter import (
    route,
    start_server,
    Page,
    Header,
    Text,
    Button,
    TextBox,
    SelectBox,
    CheckBox,
    TextArea,
    LineBreak,
    HorizontalRule,
    BulletedList,
    Table,
    Box,
    assert_equal,
    set_website_title,
    set_site_information,
    hide_debug_information,
    set_website_framed,
    update_style,
    change_background_color,
)

# ==============================================================================
# GITHUB PAGES SITE CONFIGURATION (Step 0)
# ==============================================================================

set_website_title("PHYS227 & Calculus Interactive Platform")
set_site_information(
    author="Jacob Muzzi",
    description=(
        "Interactive solver, in-person lab manual, and educational reference for "
        "classic physics experiments, step-by-step calculus calculations, and "
        "engineering course applications."
    ),
    sources="UDel PHYS227 Lab Manuals (Labs 1-9) and Drafter Documentation.",
    planning=[],
    links=["https://github.com/your-username/your-repository"],
)
hide_debug_information()
set_website_framed(False)


# ==============================================================================
# GLOBAL CONSTANTS (No mutable global variables)
# ==============================================================================

GRAVITY_STD: float = 9.81
GRAVITY_PROJ: float = 9.80

TABLE1_METALS: dict[str, float] = {
    "Magnesium": 1.74,
    "Aluminum": 2.70,
    "Titanium": 4.54,
    "Zinc": 7.13,
    "Chromium": 7.15,
    "Tin": 7.30,
    "Manganese": 7.44,
    "Iron": 7.87,
    "Cadmium": 8.69,
    "Brass": 8.70,
    "Cobalt": 8.86,
    "Nickel": 8.91,
    "Copper": 8.93,
    "Molybdenum": 10.22,
    "Silver": 10.50,
    "Lead": 11.34,
    "Mercury": 13.53,
    "Uranium": 18.95,
    "Tungsten": 19.25,
    "Gold": 19.28,
    "Plutonium": 19.82,
    "Platinum": 21.46,
}

LAB_TOPICS: list[str] = [
    "Lab 1: Archimedes Water Displacement Density",
    "Lab 2: Atwood Machine Gravity Acceleration",
    "Lab 3: Suspended Cable Tension & Equilibrium",
    "Lab 4: Spring-Launcher Table-Edge Projectile",
    "Lab 5: Towed Sled Kinetic Friction",
    "Lab 6: Vertical Bungee Hooke's Law Energy",
    "Lab 7: Magnetic Cart Rebound Impulse-Momentum",
    "Lab 8: Flywheel & Slender Bar Rotational Inertia",
    "Lab 9: Long-Wire Foucault Pendulum & Small Angle",
]

LAB_DETAILS: dict[str, dict[str, Any]] = {
    "Lab 1: Archimedes Water Displacement Density": {
        "labels": [
            "Specimen Mass m (g):",
            "Mass Uncertainty δm (g):",
            "Initial Water Vol V_i (mL):",
            "Submerged Water Vol V_f (mL):",
        ],
        "defaults": ["134.5", "0.2", "50.0", "65.0"],
        "general_idea": (
            "Proves Archimedes' Principle and uncertainty propagation by determining "
            "the density ρ = m / (V_f − V_i) of an irregular metal sample via fluid "
            "displacement, rounding error to 1–2 significant figures, and matching "
            "against standard reference metals within 2σ agreement."
        ),
        "procedure": [
            "1. Zero a digital balance and record dry mass m and scale uncertainty δm.",
            "2. Fill a 100 mL graduated cylinder halfway with water and read V_i at eye level (±0.2 mL).",
            "3. Gently slide the specimen into the cylinder without splashing and record V_f.",
            "4. Compute displaced volume V = V_f − V_i, propagate uncertainties, and match Table 1 metals.",
        ],
    },
    "Lab 2: Atwood Machine Gravity Acceleration": {
        "labels": [
            "Lighter Mass m₁ (kg):",
            "Heavier Mass m₂ (kg):",
            "Drop Distance d (m):",
            "Measured Fall Time t (s):",
        ],
        "defaults": ["0.200", "0.220", "1.000", "2.060"],
        "general_idea": (
            "Demonstrates Newton's Second Law for coupled systems by slowing vertical "
            "free-fall with a counterweighted pulley. Measuring drop time t over height d "
            "yields g_exp = [2d(m₁ + m₂)] / [t²(m₂ − m₁)], tested against 9.81 m/s²."
        ),
        "procedure": [
            "1. Mount a low-friction smart pulley to a vertical ring stand and thread a light string over it.",
            "2. Attach mass m₁ to one end and heavier mass m₂ to the other at height d above a foam pad.",
            "3. Release m₂ from rest while starting a photogate timer; record fall time t across 5 trials.",
            "4. Compute experimental g and check 2σ agreement with 9.81 m/s².",
        ],
    },
    "Lab 3: Suspended Cable Tension & Equilibrium": {
        "labels": [
            "Left Load Mass m₁ (g):",
            "Left Cable Angle θ₁ (deg CCW):",
            "Right Load Mass m₂ (g):",
            "Right Cable Angle θ₂ (deg CCW):",
        ],
        "defaults": ["250.0", "35.0", "300.0", "140.0"],
        "general_idea": (
            "Demonstrates 2D static vector equilibrium (ΣF_x = 0, ΣF_y = 0) using a "
            "suspended junction ring (like overhead traffic-light cables) where a third "
            "anchor line supplies the exact balancing equilibrant vector."
        ),
        "procedure": [
            "1. Connect three lightweight cords to a central steel ring above a protractor board.",
            "2. Route Cord 1 over a pulley at angle θ₁ with mass m₁, and Cord 2 at θ₂ with mass m₂.",
            "3. Compute resultant components F_x and F_y, then place Cord 3 at θ_eq = θ_net + 180°.",
            "4. Verify that the central ring floats centered without touching the center pin.",
        ],
    },
    "Lab 4: Spring-Launcher Table-Edge Projectile": {
        "labels": [
            "Spring Constant k (N/m):",
            "Spring Compression Δx (m):",
            "Table Drop Height h (m):",
            "Measured Range x_meas (m):",
        ],
        "defaults": ["120.0", "0.080", "0.950", "1.210"],
        "general_idea": (
            "Combines elastic potential energy (½kΔx² = ½mv₀²) with independent 2D "
            "kinematic trajectories to predict horizontal landing range x_pred = v₀√(2h/g) "
            "of a steel ball launched horizontally off a lab bench."
        ),
        "procedure": [
            "1. Clamp a horizontal spring launcher flush with a lab bench and measure drop height h.",
            "2. Load a 0.025 kg steel sphere, compress the spring by Δx, and fire onto carbon paper.",
            "3. Measure horizontal landing distance x_meas from the plumb-bob floor mark.",
            "4. Compare x_meas against theoretical range x_pred using the 2σ test.",
        ],
    },
    "Lab 5: Towed Sled Kinetic Friction": {
        "labels": [
            "Sled Mass m_sled (kg):",
            "Hanging Tow Mass m_h (kg):",
            "Measured Accel a (m/s²):",
            "Track Incline Angle θ (deg):",
        ],
        "defaults": ["0.450", "0.180", "1.450", "5.0"],
        "general_idea": (
            "Isolates sliding kinetic friction f_k = μ_k·N on a tilted wooden track by "
            "balancing gravitational, normal, and tension forces on a coupled sled-and-"
            "pulley system."
        ),
        "procedure": [
            "1. Weigh a felt-bottomed wooden sled (m_sled) and set track incline to angle θ.",
            "2. Attach a tow string from the sled over a track-end pulley to hanging mass m_h.",
            "3. Give the sled a gentle nudge upward and record constant acceleration a via sensor.",
            "4. Solve for kinetic friction force f_k, normal force N, and coefficient μ_k.",
        ],
    },
    "Lab 6: Vertical Bungee Hooke's Law Energy": {
        "labels": [
            "Bungee Stiffness k (N/m):",
            "Unstretched Length y_s (m):",
            "Current Height y (m):",
            "Instantaneous Speed v (m/s):",
        ],
        "defaults": ["14.5", "0.400", "0.520", "0.850"],
        "general_idea": (
            "Verifies conservation of total mechanical energy (E_tot = K + U_g + U_s) "
            "for a 0.100 kg jumper oscillating vertically on an elastic cord."
        ),
        "procedure": [
            "1. Suspend an elastic bungee cord from a support and measure relaxed length y_s.",
            "2. Hang a 0.100 kg mass, pull downward to stretch the cord, and release cleanly.",
            "3. Record simultaneous height y(t) and velocity v(t) with an ultrasonic sensor.",
            "4. Verify that K + U_g + U_s remains constant at top, middle, and bottom points.",
        ],
    },
    "Lab 7: Magnetic Cart Rebound Impulse-Momentum": {
        "labels": [
            "Cart Mass m (kg):",
            "Incoming Velocity v_i (m/s):",
            "Rebound Velocity v_f (m/s):",
            "Force Sensor Impulse J (N·s):",
        ],
        "defaults": ["0.500", "-0.620", "0.580", "0.605"],
        "general_idea": (
            "Directly tests the Impulse-Momentum Theorem (J = ∫ F dt = Δp = m(v_f − v_i)) "
            "during a non-contact magnetic bumper collision."
        ),
        "procedure": [
            "1. Level a low-friction dynamics track and mount a force sensor with a magnetic bumper.",
            "2. Roll a cart of mass m with an opposing magnet toward the bumper while tracking velocity.",
            "3. Integrate the Force vs. Time collision spike for impulse J and read v_i and v_f.",
            "4. Check whether Δp and J agree within 2σ experimental uncertainty.",
        ],
    },
    "Lab 8: Flywheel & Slender Bar Rotational Inertia": {
        "labels": [
            "Flywheel Mass m_d (kg):",
            "Flywheel Diameter D (m):",
            "Slender Bar Mass m_p (kg):",
            "Slender Bar Length L (m):",
        ],
        "defaults": ["1.250", "0.240", "0.320", "0.450"],
        "general_idea": (
            "Compares how mass distribution controls rotational resistance (I = ∫ r² dm) "
            "between a uniform solid flywheel rotor (½MR²) and a rotating slender bar "
            "(1/12 M(w² + L²))."
        ),
        "procedure": [
            "1. Measure mass and outer diameter D of a solid aluminum flywheel rotor.",
            "2. Measure mass and length L of a uniform rectangular metal bar (width 0.075 m).",
            "3. Mount each rigid body on a rotary spindle and apply a known hanging torque.",
            "4. Compute theoretical moments of inertia I_flywheel and I_bar.",
        ],
    },
    "Lab 9: Long-Wire Foucault Pendulum & Small Angle": {
        "labels": [
            "Wire Length L (m):",
            "Measured Period T (s):",
            "Release Angle θ₀ (deg):",
            "Period/g Uncertainty δg:",
        ],
        "defaults": ["2.480", "3.162", "18.0", "0.04"],
        "general_idea": (
            "Uses a long-wire pendulum (T = 2π√(L/g)) to measure local gravitational "
            "acceleration g and quantifies the nonlinear Taylor-series correction "
            "(+θ₀²/16) when oscillation amplitude exceeds the small-angle regime."
        ),
        "procedure": [
            "1. Suspend a heavy brass bob from a high ceiling bracket and measure wire length L.",
            "2. Displace the bob by angle θ₀ on a mounted protractor and release without spin.",
            "3. Time 10 complete oscillations across a central photogate to find period T.",
            "4. Compute g, evaluate the finite-amplitude period shift, and verify 2σ agreement.",
        ],
    },
}

CALCULATION_TYPES: list[str] = [
    "Derivative (d/dx)",
    "Partial Derivative (∂/∂x or ∂/∂y)",
    "Indefinite Integral (∫ f(x) dx)",
    "Definite Integral (∫_a^b f(x) dx)",
    "Double Integral (∬ f(x,y) dx dy)",
    "Limit (lim_{x→a} f(x))",
    "Taylor Series Expansion",
]

TUTOR_TOPICS: list[str] = [
    "Derivatives & Chain Rule",
    "Partial Derivatives",
    "Indefinite & Definite Integrals",
    "Double Integrals (Iterated)",
    "Limits & L'Hopital's Rule",
    "Taylor Series",
]

CONCEPT_GUIDES: dict[str, str] = {
    "Derivatives & Chain Rule": (
        "Plain Idea: A derivative measures how fast a quantity is changing at one exact "
        "instant (like a car's speedometer reading). Rules: Power Rule d/dx[xⁿ] = n·xⁿ⁻¹, "
        "Product Rule (fg)' = f'g + fg', and Chain Rule d/dx[f(g(x))] = f'(g(x))·g'(x)."
    ),
    "Partial Derivatives": (
        "Plain Idea: When an outcome depends on two variables at once (such as pressure "
        "depending on both temperature and volume), ∂f/∂x measures sensitivity to x alone "
        "while freezing y as a constant."
    ),
    "Indefinite & Definite Integrals": (
        "Plain Idea: Integration adds up infinitely many tiny slices. An indefinite integral "
        "recovers the general anti-derivative F(x) + C, while a definite integral computes "
        "total accumulated change F(b) − F(a) between start a and end b."
    ),
    "Double Integrals (Iterated)": (
        "Plain Idea: A double integral sums a quantity across a 2D flat region—such as "
        "finding total mass from a varying density plate or total water force on a dam—by "
        "integrating first along x and then along y."
    ),
    "Limits & L'Hopital's Rule": (
        "Plain Idea: A limit predicts what value a system approaches as an input gets "
        "arbitrarily close to a target point a. When a ratio approaches 0/0 or ∞/∞, "
        "L'Hopital's Rule compares the rates of change f'(x)/g'(x) instead."
    ),
    "Taylor Series": (
        "Plain Idea: A Taylor series replaces a complicated curved function near x = a "
        "with a simple polynomial built from its slope and curvature—the foundation for "
        "engineering linearizations like sin(θ) ≈ θ."
    ),
}

CALCULUS_APPLICATIONS_ROWS: list[list[str]] = [
    [
        "Calculus Topic",
        "Real-World Application",
        "Scientific Idea Demonstrated",
    ],
    [
        "Ordinary Derivatives (d/dx, d/dt)",
        "Kinematics (v = dx/dt, a = dv/dt), chemical reaction rates, RC circuit current",
        "Instantaneous rate of change & local conservation laws",
    ],
    [
        "Partial Derivatives (∂f/∂x, ∂f/∂y)",
        "Thermodynamic Maxwell relations, fluid velocity gradients, heat conduction",
        "Sensitivity of a state property when holding other state variables fixed",
    ],
    [
        "Definite Integrals (∫_a^b f(x) dx)",
        "Work done by variable forces/gases (∫ P dV), impulse (∫ F dt), beam deflection",
        "Accumulation of continuous quantities & conservation of energy/momentum",
    ],
    [
        "Double & Surface Integrals (∬ f dA)",
        "Hydrostatic force on submerged dams, center of mass, area moment of inertia",
        "Spatial distribution of pressure, mass, and resistance to bending/rotation",
    ],
    [
        "Limits (lim_{x→a})",
        "Terminal velocity (t → ∞), continuum hypothesis in fluids (ΔV → 0)",
        "Asymptotic equilibrium & transition from discrete molecules to continuous media",
    ],
    [
        "Taylor Series Expansions",
        "Small-angle pendulum approximation (sin θ ≈ θ), linearized control systems",
        "Linearization of nonlinear physical systems near stable equilibrium",
    ],
]

ENGINEERING_COURSES: list[str] = [
    "Thermodynamics",
    "Statics",
    "Fluid Mechanics",
    "Kinetics & Dynamics",
    "Mechanics of Materials",
    "Heat Transfer",
]

COURSE_OVERVIEWS: dict[str, dict[str, Any]] = {
    "Thermodynamics": {
        "plain_summary": (
            "Studies how engines, turbines, and refrigerators convert heat into useful "
            "mechanical work, and why no heat engine can ever reach 100% efficiency."
        ),
        "scientific_idea": (
            "Conservation of energy (1st Law) and entropy generation / irreversibility "
            "(2nd Law) across control volumes and closed piston-cylinder systems."
        ),
        "calculus_used": (
            "Definite integrals compute piston boundary work (W = ∫ P dV); partial "
            "derivatives link pressure, volume, and temperature through Maxwell relations."
        ),
        "key_formulas": [
            "Polytropic Boundary Work: W = (P₂V₂ − P₁V₁) / (1 − n)  [or P₁V₁·ln(V₂/V₁) if n = 1]",
            "First Law Closed System: ΔU = Q − W",
            "Ideal Gas Entropy Change: Δs = c_p·ln(T₂/T₁) − R·ln(P₂/P₁)",
            "Carnot Max Thermal Efficiency: η_max = 1 − (T_cold / T_hot)",
        ],
    },
    "Statics": {
        "plain_summary": (
            "Analyzes bridges, trusses, cranes, and buildings that remain completely at "
            "rest under heavy loads by ensuring all forces and twisting torques cancel out."
        ),
        "scientific_idea": (
            "Static equilibrium of rigid bodies where net external force and net external "
            "moment vanish (ΣF = 0, ΣM = 0)."
        ),
        "calculus_used": (
            "Definite and double integrals locate balance points (centroids) and sum up "
            "continuous distributed loads like snow or wind pressure across beams."
        ),
        "key_formulas": [
            "2D/3D Equilibrium: ΣF_x = 0,  ΣF_y = 0,  ΣM_O = 0",
            "Distributed Beam Load Resultant: F_R = ∫₀ᴸ w(x) dx acting at centroid x̄",
            "Composite Centroid: x̄ = (Σ x_i·A_i) / (Σ A_i)",
            "Capstan Belt Friction: T_tight = T_slack · e^(μ_s·β)",
        ],
    },
    "Fluid Mechanics": {
        "plain_summary": (
            "Predicts water pressure on dams, lift on airplane wings, and pressure drops "
            "inside pipelines by tracking how liquids and gases flow."
        ),
        "scientific_idea": (
            "Conservation of mass (Continuity), momentum (Navier-Stokes), and mechanical "
            "energy (Bernoulli) in moving fluids."
        ),
        "calculus_used": (
            "Partial derivatives measure fluid velocity gradients and viscous shear drag; "
            "double integrals sum hydrostatic pressure over submerged dam walls."
        ),
        "key_formulas": [
            "Hydrostatic Pressure & Dam Force: P = ρ·g·h,  F_R = ρ·g·h_c·A",
            "Continuity Equation: ρ₁A₁v₁ = ρ₂A₂v₂  (or A₁v₁ = A₂v₂ incompressible)",
            "Bernoulli Energy Equation: P₁/(ρg) + v₁²/(2g) + z₁ = P₂/(ρg) + v₂²/(2g) + z₂ + h_L",
            "Reynolds Number: Re = (ρ·v·D) / μ  (Laminar < 2300, Turbulent > 4000)",
        ],
    },
    "Kinetics & Dynamics": {
        "plain_summary": (
            "Models moving vehicles, satellites, robotic arms, and collisions by linking "
            "applied forces and torques directly to acceleration and momentum."
        ),
        "scientific_idea": (
            "Accelerated motion of particles and rigid bodies governed by Newton's 2nd Law, "
            "Work-Energy, and Impulse-Momentum."
        ),
        "calculus_used": (
            "Time derivatives convert position into velocity (v = dr/dt) and acceleration "
            "(a = dv/dt); integrals accumulate work (∫ F·dr) and collision impulse (∫ F dt)."
        ),
        "key_formulas": [
            "Translational & Rotational 2nd Law: ΣF = m·a_G,  ΣM_G = I_G·α",
            "Work & Energy Principle: T₁ + V₁ + U_(1→2,nc) = T₂ + V₂",
            "Linear & Angular Impulse: m·v₁ + ∫ F dt = m·v₂,  I·ω₁ + ∫ M dt = I·ω₂",
            "Coefficient of Restitution: e = (v_B2 − v_A2) / (v_A1 − v_B1)",
        ],
    },
    "Mechanics of Materials": {
        "plain_summary": (
            "Determines how much steel beams bend, drive shafts twist, or cables stretch "
            "under load so engineers can prevent structural failure."
        ),
        "scientific_idea": (
            "Internal stress, strain, and elastic deformation of solid structural members "
            "under axial, torsional, and bending loads."
        ),
        "calculus_used": (
            "Repeated integration transforms distributed beam load w(x) into internal shear "
            "V(x), bending moment M(x), beam slope θ(x), and deflection y(x)."
        ),
        "key_formulas": [
            "Axial Stress & Elongation: σ = P / A,  δ = ∫₀ᴸ [P(x) / (A(x)·E)] dx",
            "Torsional Shear & Twist: τ = (T·r) / J,  φ = (T·L) / (J·G)",
            "Flexural Bending Stress: σ_max = −(M·y) / I",
            "Euler-Bernoulli Beam Equation: E·I·(d⁴y / dx⁴) = w(x)",
        ],
    },
    "Heat Transfer": {
        "plain_summary": (
            "Explains how heat moves through walls, CPU heat sinks, and spacecraft shields "
            "via conduction, moving fluids (convection), and thermal radiation."
        ),
        "scientific_idea": (
            "Transport of thermal energy driven by temperature differences via Fourier's "
            "Law, Newton's Law of Cooling, and Stefan-Boltzmann radiation."
        ),
        "calculus_used": (
            "Spatial derivatives compute conductive heat flux from temperature steepness "
            "(dT/dx), while differential equations model cooling over time."
        ),
        "key_formulas": [
            "Fourier's Conduction Law: q_cond = −k·A·(dT / dx)",
            "Newton's Convection Law: q_conv = h·A·(T_s − T_∞)",
            "Stefan-Boltzmann Radiation: q_rad = ε·σ·A·(T_s⁴ − T_surr⁴)",
            "Transient Lumped Cooling: [T(t) − T_∞] / [T_i − T_∞] = e^(−t/τ)",
        ],
    },
}

SAFE_MATH_ENV: dict[str, Any] = {
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "exp": math.exp,
    "ln": math.log,
    "log": math.log,
    "sqrt": math.sqrt,
    "pi": math.pi,
    "e": math.e,
    "abs": abs,
}


# ==============================================================================
# DATACLASSES
# ==============================================================================

@dataclass
class WorkRecord:
    """Represents a single solved Physics or Calculus calculation entry."""

    section: str
    topic: str
    inputs_summary: str
    final_yield: str
    status_note: str
    raw_expr: str
    raw_params: str


@dataclass
class State:
    """Application state tracking active workspace, settings, notes, and logs."""

    active_section: str
    selected_lab: str
    selected_manual_lab: str
    selected_calc_type: str
    selected_tutor_topic: str
    selected_course: str
    show_steps_or_guide: bool
    p1_default: str
    p2_default: str
    p3_default: str
    p4_default: str
    calc_expr_saved: str
    calc_param_saved: str
    latest_physics_output: str
    latest_calculus_output: str
    user_notes: str
    records: list[WorkRecord]


# ==============================================================================
# FORMATTING & PRESENTATION HELPERS (Pretty Math Display & Read-Only Cards)
# ==============================================================================

def prettify_math_text(raw_math: str) -> str:
    """
    Convert raw programming operators (*, ^) into clean Unicode math symbols
    (·, superscripts) so displayed equations are easy to read.
    """
    superscripts: dict[str, str] = {
        "0": "⁰",
        "1": "¹",
        "2": "²",
        "3": "³",
        "4": "⁴",
        "5": "⁵",
        "6": "⁶",
        "7": "⁷",
        "8": "⁸",
        "9": "⁹",
    }

    def replace_power(match: re.Match[str]) -> str:
        digits: str = match.group(1)
        return "".join(superscripts.get(ch, ch) for ch in digits)

    formatted: str = raw_math.replace("**", "^")
    formatted = re.sub(r"\^(\d+)", replace_power, formatted)
    formatted = formatted.replace("*", "·")
    return formatted


def build_readonly_output_box(title: str, content_lines: list[str]) -> Box:
    """
    Build a clean, non-editable styled output card so users cannot accidentally
    overwrite calculated results or explanations.
    """
    header_lbl = Text(title)
    update_style(header_lbl, "font-weight", "bold")
    update_style(header_lbl, "font-size", "14px")

    body_items: list[Any] = [header_lbl, LineBreak()]
    for line in content_lines:
        if line.strip():
            body_items.append(Text(line))
            body_items.append(LineBreak())

    card = Box(*body_items)
    change_background_color(card, "#f1f5f9")
    update_style(card, "border", "1px solid #94a3b8")
    update_style(card, "padding", "12px")
    update_style(card, "border-radius", "6px")
    return card


def build_navigation_bar(state: State) -> list[Any]:
    """
    Create shared top navigation buttons across all workspaces, highlighting the
    active page button and showing a clear current-location indicator.
    """
    nav_specs: list[tuple[str, str, str]] = [
        ("Overview", "Home / Overview", "/"),
        ("Physics Idea and Applications", "1. Physics Labs & Manual", "/physics"),
        (
            "Calculus Calculations and Explanations",
            "2. Calculus Solver & Tutor",
            "/calculus",
        ),
        (
            "Engineering & Science Applications Info",
            "3. Engineering Applications",
            "/applications",
        ),
        ("Combined Report Log", "Session Report Log", "/log"),
    ]

    buttons: list[Any] = []
    for section_key, label, route_url in nav_specs:
        is_current: bool = state.active_section == section_key
        btn_label: str = f"● {label} (Current)" if is_current else label
        btn = Button(btn_label, route_url)
        if is_current:
            change_background_color(btn, "#1d4ed8")
            update_style(btn, "color", "#ffffff")
            update_style(btn, "border", "2px solid #1e3a8a")
            update_style(btn, "font-weight", "bold")
        else:
            change_background_color(btn, "#e2e8f0")
            update_style(btn, "color", "#0f172a")
        buttons.append(btn)

    location_banner = Text(f"You are currently viewing: {state.active_section}")
    update_style(location_banner, "font-weight", "bold")
    update_style(location_banner, "color", "#1d4ed8")

    return [
        *buttons,
        LineBreak(),
        location_banner,
        HorizontalRule(),
    ]


# ==============================================================================
# SECTION 1 HELPER FUNCTIONS: PHYSICS & STATISTICAL ERROR ANALYSIS
# ==============================================================================

def parse_float_list(raw_text: str) -> list[float]:
    """Parse a comma- or space-separated string into a list of floats."""
    cleaned: str = raw_text.replace(",", " ")
    tokens: list[str] = cleaned.split()
    values: list[float] = []
    for token in tokens:
        values.append(float(token))
    return values


def round_phys227(value: float, error: float) -> tuple[str, str]:
    """
    Round a value and its error according to PHYS227 Lab 1 rules:
    1 sig fig for error (2 sig figs if the first non-zero digit is 1).
    """
    abs_err: float = abs(error)
    if abs_err == 0.0:
        return f"{value:.4f}", "0.0"
    order: int = math.floor(math.log10(abs_err))
    first_digit: int = int(abs_err / (10 ** order))
    sig_figs: int = 2 if first_digit == 1 else 1
    decimals: int = -order + (sig_figs - 1)
    rounded_err: float = round(abs_err, decimals)
    rounded_val: float = round(value, decimals)
    if decimals > 0:
        return f"{rounded_val:.{decimals}f}", f"{rounded_err:.{decimals}f}"
    return f"{int(round(rounded_val))}", f"{int(round(rounded_err))}"


def evaluate_discrepancy(
    val_a: float, err_a: float, val_b: float, err_b: float
) -> tuple[float, float, bool]:
    """
    Apply the PHYS227 discrepancy criterion:
    d = |A - B| <= 2 * sqrt(delta_A^2 + delta_B^2).
    """
    diff: float = abs(val_a - val_b)
    combined_err: float = math.sqrt(err_a ** 2 + err_b ** 2)
    threshold: float = 2.0 * combined_err
    agrees: bool = diff <= threshold
    return diff, threshold, agrees


def compute_sample_stats(values: list[float]) -> tuple[float, float]:
    """Compute sample mean and sample standard deviation (N - 1 denominator)."""
    count: int = len(values)
    mean_val: float = sum(values) / count
    sq_diffs: float = 0.0
    for item in values:
        sq_diffs += (item - mean_val) ** 2
    std_dev: float = math.sqrt(sq_diffs / (count - 1))
    return mean_val, std_dev


def identify_matching_metals(density: float, err_density: float) -> list[str]:
    """Return all Table 1 metals whose density agrees within 2*delta_d."""
    matches: list[str] = []
    for metal, std_rho in TABLE1_METALS.items():
        _, _, ok = evaluate_discrepancy(density, err_density, std_rho, 0.01)
        if ok:
            matches.append(f"{metal} ({std_rho:.2f} g/cm³)")
    return matches


def solve_physics_formula(
    lab_name: str,
    p1: float,
    p2: float,
    p3: float,
    p4: float,
) -> tuple[str, str, str]:
    """
    Solve the selected classic physics experiment given four numeric inputs.
    Returns (inputs_summary, formatted_result, status_note).
    """
    if lab_name == "Lab 1: Archimedes Water Displacement Density":
        vol: float = max(0.01, p4 - p3)
        dvol: float = math.sqrt(0.2 ** 2 + 0.2 ** 2)
        rho: float = p1 / vol
        drho: float = rho * math.sqrt((p2 / p1) ** 2 + (dvol / vol) ** 2)
        rho_s, drho_s = round_phys227(rho, drho)
        metals: list[str] = identify_matching_metals(rho, drho)
        metal_txt: str = ", ".join(metals) if metals else "None in Table 1"
        summary: str = f"m={p1}g, Vi={p3}mL, Vf={p4}mL"
        res: str = f"ρ = ({rho_s} ± {drho_s}) g/cm³ | Matches: {metal_txt}"
        status: str = "Matched Metal" if metals else "No Match"
        return summary, res, status

    if lab_name == "Lab 2: Atwood Machine Gravity Acceleration":
        acc: float = (2.0 * p3) / (p4 ** 2)
        g_exp: float = acc * (p1 + p2) / max(1e-6, p2 - p1)
        _, _, ok = evaluate_discrepancy(g_exp, 0.15, GRAVITY_STD, 0.03)
        summary = f"m₁={p1}kg, m₂={p2}kg, d={p3}m, t={p4}s"
        res = f"a = {acc:.3f} m/s² | g_exp = {g_exp:.3f} m/s² (Agrees w/ 9.81: {ok})"
        return summary, res, "In Agreement" if ok else "Discrepancy"

    if lab_name == "Lab 3: Suspended Cable Tension & Equilibrium":
        f1: float = (p1 / 1000.0) * GRAVITY_STD
        f2: float = (p3 / 1000.0) * GRAVITY_STD
        fx: float = f1 * math.cos(math.radians(p2)) + f2 * math.cos(math.radians(p4))
        fy: float = f1 * math.sin(math.radians(p2)) + f2 * math.sin(math.radians(p4))
        f_net: float = math.hypot(fx, fy)
        eq_ang: float = (math.degrees(math.atan2(fy, fx)) + 180.0) % 360.0
        eq_mass: float = (f_net / GRAVITY_STD) * 1000.0
        summary = f"m₁={p1}g@{p2}°, m₂={p3}g@{p4}°"
        res = f"Anchor Tension: {f_net:.4f} N ({eq_mass:.2f} g) at {eq_ang:.2f}° CCW"
        return summary, res, "Balanced"

    if lab_name == "Lab 4: Spring-Launcher Table-Edge Projectile":
        ball_mass: float = 0.025
        v0: float = math.sqrt((p1 * (p2 ** 2)) / ball_mass)
        x_pred: float = v0 * math.sqrt(2.0 * p3 / GRAVITY_PROJ)
        _, _, ok = evaluate_discrepancy(p4, 0.02, x_pred, 0.03)
        summary = f"k={p1}N/m, Δx={p2}m, h={p3}m, x_meas={p4}m"
        res = f"v₀ = {v0:.3f} m/s | x_pred = {x_pred:.4f} m vs x_meas = {p4:.4f} m (Agrees: {ok})"
        return summary, res, "In Agreement" if ok else "Discrepancy"

    if lab_name == "Lab 5: Towed Sled Kinetic Friction":
        rad: float = math.radians(p4)
        f_k: float = (
            p2 * GRAVITY_STD
            - (p1 + p2) * p3
            - p1 * GRAVITY_STD * math.sin(rad)
        )
        normal: float = p1 * GRAVITY_STD * math.cos(rad)
        mu_k: float = f_k / normal
        summary = f"m_sled={p1}kg, m_h={p2}kg, a={p3}m/s², θ={p4}°"
        res = f"μ_k = {mu_k:.4f} (f_k = {f_k:.4f} N, N = {normal:.4f} N)"
        return summary, res, "Valid μ_k" if mu_k >= 0.0 else "Check Inputs"

    if lab_name == "Lab 6: Vertical Bungee Hooke's Law Energy":
        mass: float = 0.100
        k_en: float = 0.5 * mass * (p4 ** 2)
        ug_en: float = mass * GRAVITY_STD * p3
        us_en: float = 0.5 * p1 * ((p3 - p2) ** 2)
        e_tot: float = k_en + ug_en + us_en
        summary = f"k={p1}N/m, y_s={p2}m, y={p3}m, v={p4}m/s"
        res = f"E_tot = {e_tot:.5f} J (K={k_en:.4f}, U_g={ug_en:.4f}, U_s={us_en:.4f})"
        return summary, res, "Conserved"

    if lab_name == "Lab 7: Magnetic Cart Rebound Impulse-Momentum":
        dp: float = p1 * (p3 - p2)
        _, _, ok = evaluate_discrepancy(dp, 0.015, p4, 0.015)
        summary = f"m={p1}kg, v_i={p2}m/s, v_f={p3}m/s, J={p4}N·s"
        res = f"Δp = {dp:.4f} N·s vs J = {p4:.4f} N·s (Agrees: {ok})"
        return summary, res, "In Agreement" if ok else "Discrepancy"

    if lab_name == "Lab 8: Flywheel & Slender Bar Rotational Inertia":
        i_disk: float = 0.5 * p1 * ((p2 / 2.0) ** 2)
        i_plate: float = (1.0 / 12.0) * p3 * (0.075 ** 2 + p4 ** 2)
        summary = f"m_d={p1}kg, D={p2}m, m_p={p3}kg, L={p4}m"
        res = f"I_flywheel = {i_disk:.6e} kg·m² | I_bar = {i_plate:.6e} kg·m²"
        return summary, res, "Computed"

    # Lab 9: Long-Wire Foucault Pendulum & Small Angle
    g_pend: float = (4.0 * (math.pi ** 2) * p1) / (p2 ** 2)
    rad_amp: float = math.radians(p3)
    pct_shift: float = ((1.0 / 16.0) * (rad_amp ** 2)) * 100.0
    _, _, ok = evaluate_discrepancy(g_pend, p4, GRAVITY_STD, 0.03)
    summary = f"L={p1}m, T={p2}s, θ₀={p3}°"
    res = f"g = ({g_pend:.3f} ± {p4:.3f}) m/s² | Small-angle shift: +{pct_shift:.3f}%"
    return summary, res, "In Agreement" if ok else "Discrepancy"


# ==============================================================================
# SECTION 2 HELPER FUNCTIONS: PURE-PYTHON SYMBOLIC & NUMERICAL CALCULUS ENGINE
# Advanced Technique Note (beyond CISC108): Uses `re` regular expressions for
# polynomial term parsing and restricted `eval` (with `__builtins__` disabled)
# to evaluate general transcendental expressions safely.
# ==============================================================================

def normalize_expr_string(expr_text: str) -> str:
    """
    Convert user math notation (like 3x^2 + 4x - 5) into valid Python syntax
    (3*x**2 + 4*x - 5).
    """
    cleaned: str = expr_text.strip().replace("^", "**")
    cleaned = re.sub(r"(\d)([a-zA-Z\(])", r"\1*\2", cleaned)
    cleaned = re.sub(r"([xy])([xy\(])", r"\1*\2", cleaned)
    return cleaned


def eval_math_at(expr_text: str, x_val: float, y_val: float = 0.0) -> float:
    """Safely evaluate a math expression string at numerical (x, y) coordinates."""
    py_expr: str = normalize_expr_string(expr_text)
    local_vars: dict[str, Any] = dict(SAFE_MATH_ENV)
    local_vars["x"] = x_val
    local_vars["y"] = y_val
    return float(eval(py_expr, {"__builtins__": {}}, local_vars))


def parse_monomial_terms(expr_text: str) -> list[tuple[float, int, int]] | None:
    """
    Parse a polynomial in x and y into a list of (coeff, x_pow, y_pow) tuples.
    Returns None if the expression contains non-polynomial functions (e.g., sin).
    """
    compact: str = expr_text.replace(" ", "").replace("**", "^")
    if not compact:
        return None
    if compact[0] not in "+-":
        compact = "+" + compact
    raw_terms: list[str] = re.findall(r"[+-][^+-]+", compact)
    if "".join(raw_terms) != compact:
        return None

    parsed: list[tuple[float, int, int]] = []
    pattern = re.compile(
        r"^([+-]?\d*\.?\d*)\*?"
        r"(?:(x)(?:\^(\d+))?)?\*?"
        r"(?:(y)(?:\^(\d+))?)?$"
    )
    for term in raw_terms:
        match = pattern.match(term)
        if not match:
            return None
        c_str, has_x, x_exp_s, has_y, y_exp_s = match.groups()
        if c_str in ("", "+"):
            coeff: float = 1.0
        elif c_str == "-":
            coeff = -1.0
        else:
            coeff = float(c_str)
        x_pow: int = int(x_exp_s) if x_exp_s else (1 if has_x else 0)
        y_pow: int = int(y_exp_s) if y_exp_s else (1 if has_y else 0)
        parsed.append((coeff, x_pow, y_pow))
    return parsed


def format_polynomial(terms: list[tuple[float, int, int]]) -> str:
    """Format a list of (coeff, x_pow, y_pow) monomials into clean algebra text."""
    pieces: list[str] = []
    for coeff, x_pow, y_pow in terms:
        if abs(coeff) < 1e-12:
            continue
        sign: str = " - " if coeff < 0 else (" + " if pieces else "")
        mag: float = abs(coeff)
        mag_s: str = f"{int(mag)}" if mag.is_integer() else f"{mag:.4g}"
        var_part: str = ""
        if x_pow == 1:
            var_part += "x"
        elif x_pow > 1:
            var_part += f"x^{x_pow}"
        if y_pow == 1:
            var_part += ("*y" if var_part else "y")
        elif y_pow > 1:
            var_part += (f"*y^{y_pow}" if var_part else f"y^{y_pow}")
        if not var_part:
            pieces.append(f"{sign}{mag_s}")
        elif mag_s == "1":
            pieces.append(f"{sign}{var_part}")
        else:
            pieces.append(f"{sign}{mag_s}*{var_part}")
    return "".join(pieces) if pieces else "0"


def eval_polynomial(
    terms: list[tuple[float, int, int]], x_val: float, y_val: float = 0.0
) -> float:
    """Evaluate a parsed monomial list at (x_val, y_val)."""
    total: float = 0.0
    for coeff, x_pow, y_pow in terms:
        total += coeff * (x_val ** x_pow) * (y_val ** y_pow)
    return total


def simpson_1d(expr_text: str, a_val: float, b_val: float, n_steps: int = 200) -> float:
    """Compute a high-accuracy 1D definite integral using Composite Simpson's Rule."""
    h_step: float = (b_val - a_val) / n_steps
    total: float = eval_math_at(expr_text, a_val) + eval_math_at(expr_text, b_val)
    for idx in range(1, n_steps):
        weight: float = 4.0 if idx % 2 == 1 else 2.0
        total += weight * eval_math_at(expr_text, a_val + idx * h_step)
    return total * (h_step / 3.0)


def compute_derivative_steps(
    expr_text: str, var_name: str, order: int
) -> tuple[str, str]:
    """Compute ordinary or partial derivatives with plain-language steps."""
    pretty_in: str = prettify_math_text(expr_text)
    steps: list[str] = [
        f"Concept: Finding the instantaneous rate of change of f = {pretty_in} with respect to '{var_name}'.",
    ]
    if var_name == "y":
        steps.append("Method: Treat 'x' as a fixed number and differentiate each y-power term.")
    else:
        steps.append("Method: Multiply each term's coefficient by its exponent and reduce the power by 1.")

    terms = parse_monomial_terms(expr_text)
    if terms is not None:
        curr_terms: list[tuple[float, int, int]] = terms
        for step_idx in range(1, order + 1):
            next_terms: list[tuple[float, int, int]] = []
            for coeff, x_pow, y_pow in curr_terms:
                if var_name == "x" and x_pow > 0:
                    next_terms.append((coeff * x_pow, x_pow - 1, y_pow))
                elif var_name == "y" and y_pow > 0:
                    next_terms.append((coeff * y_pow, x_pow, y_pow - 1))
            curr_terms = next_terms
            res_str: str = prettify_math_text(format_polynomial(curr_terms))
            steps.append(f"Step {step_idx}: Derivative #{step_idx} = {res_str}")
        final_yield: str = prettify_math_text(format_polynomial(curr_terms))
        steps.append(f"Final Result: {final_yield}")
        return "\n".join(steps), final_yield

    h_diff: float = 1e-5
    x0: float = 1.0
    deriv_at_1: float = (
        eval_math_at(expr_text, x0 + h_diff) - eval_math_at(expr_text, x0 - h_diff)
    ) / (2.0 * h_diff)
    steps.append(
        f"Result: Using symmetric slope approximation near x = 1 gives f'(1) ≈ {deriv_at_1:.6f}."
    )
    final_yield = f"f'(1) ≈ {deriv_at_1:.6f}"
    return "\n".join(steps), final_yield


def compute_integral_steps(
    expr_text: str, calc_type: str, params: list[float]
) -> tuple[str, str]:
    """Compute indefinite, definite, or double integrals with clear explanations."""
    pretty_in: str = prettify_math_text(expr_text)
    steps: list[str] = [f"Concept: Accumulating continuous slices of f = {pretty_in}."]
    terms = parse_monomial_terms(expr_text)

    if calc_type == "Indefinite Integral (∫ f(x) dx)":
        if terms is not None:
            anti_terms: list[tuple[float, int, int]] = []
            for coeff, x_pow, y_pow in terms:
                anti_terms.append((coeff / (x_pow + 1), x_pow + 1, y_pow))
            anti_str: str = prettify_math_text(format_polynomial(anti_terms))
            final_yield: str = f"{anti_str} + C"
            steps.append("Method: Raise each x-exponent by 1 and divide by the new power.")
            steps.append(f"Final Result (including arbitrary constant C): {final_yield}")
            return "\n".join(steps), final_yield
        steps.append("Method: General antiderivative form for non-polynomial expression.")
        return "\n".join(steps), f"∫({pretty_in}) dx + C"

    if calc_type == "Definite Integral (∫_a^b f(x) dx)":
        a_val: float = params[0] if len(params) >= 1 else 0.0
        b_val: float = params[1] if len(params) >= 2 else 1.0
        if terms is not None:
            anti_terms = [
                (coeff / (x_pow + 1), x_pow + 1, y_pow)
                for coeff, x_pow, y_pow in terms
            ]
            anti_str = prettify_math_text(format_polynomial(anti_terms))
            f_b: float = eval_polynomial(anti_terms, b_val)
            f_a: float = eval_polynomial(anti_terms, a_val)
            net_area: float = f_b - f_a
            final_yield = (
                f"{int(round(net_area))}"
                if abs(net_area - round(net_area)) < 1e-9
                else f"{net_area:.6g}"
            )
            steps.append(f"Step 1: Find antiderivative F(x) = {anti_str}.")
            steps.append(
                f"Step 2: Subtract start value from end value: F({b_val}) − F({a_val}) = "
                f"{f_b:.6g} − {f_a:.6g} = {final_yield}."
            )
            return "\n".join(steps), final_yield

        num_area: float = simpson_1d(expr_text, a_val, b_val)
        final_yield = f"{num_area:.6g}"
        steps.append(
            f"Method: Parabolic area summation (Simpson's Rule) on [{a_val}, {b_val}] = {final_yield}."
        )
        return "\n".join(steps), final_yield

    # Double Integral: ∬ f(x, y) dx dy over [x0, x1] x [y0, y1]
    x0: float = params[0] if len(params) >= 1 else 0.0
    x1: float = params[1] if len(params) >= 2 else 1.0
    y0: float = params[2] if len(params) >= 3 else 0.0
    y1: float = params[3] if len(params) >= 4 else 1.0

    if terms is not None:
        inner_y_terms: list[tuple[float, int, int]] = []
        for coeff, x_pow, y_pow in terms:
            new_c: float = (coeff / (x_pow + 1)) * (x1 ** (x_pow + 1) - x0 ** (x_pow + 1))
            inner_y_terms.append((new_c, 0, y_pow))
        inner_str: str = prettify_math_text(format_polynomial(inner_y_terms))

        outer_y_terms: list[tuple[float, int, int]] = [
            (coeff / (y_pow + 1), 0, y_pow + 1)
            for coeff, _, y_pow in inner_y_terms
        ]
        vol_val: float = eval_polynomial(outer_y_terms, 0.0, y1) - eval_polynomial(
            outer_y_terms, 0.0, y0
        )
        final_yield = (
            f"{int(round(vol_val))}"
            if abs(vol_val - round(vol_val)) < 1e-9
            else f"{vol_val:.6g}"
        )
        steps.append(
            f"Step 1 (Inner Slice along x from {x0} to {x1}): g(y) = {inner_str}"
        )
        steps.append(
            f"Step 2 (Outer Sum along y from {y0} to {y1}): Total Volume = {final_yield}"
        )
        return "\n".join(steps), final_yield

    steps.append("Note: Double integral solver expects a polynomial in x and y.")
    return "\n".join(steps), "Unsupported Form"


def solve_calculus_query(
    calc_type: str, expr_text: str, param_text: str
) -> tuple[str, str]:
    """
    Dispatch any supported calculus operation and return (steps_text, final_yield).
    Handles empty or invalid syntax gracefully without external libraries.
    """
    if not expr_text.strip():
        return (
            "Please enter a mathematical function in the box above (for example: x^2 + 3*x).",
            "No Function Entered",
        )

    try:
        params: list[float] = parse_float_list(
            param_text.replace("x", "0").replace("y", "1")
        )
    except ValueError as exc:
        return f"Parameter Format Note: {exc}", "Invalid Parameter"

    try:
        if calc_type == "Derivative (d/dx)":
            order: int = int(params[0]) if len(params) >= 1 else 1
            return compute_derivative_steps(expr_text, "x", max(1, order))

        if calc_type == "Partial Derivative (∂/∂x or ∂/∂y)":
            var_choice: str = "y" if "y" in param_text.lower() else "x"
            return compute_derivative_steps(expr_text, var_choice, 1)

        if "Integral" in calc_type:
            return compute_integral_steps(expr_text, calc_type, params)

        if calc_type == "Limit (lim_{x→a} f(x))":
            point_a: float = params[0] if len(params) >= 1 else 0.0
            left_val: float = eval_math_at(expr_text, point_a - 1e-6)
            right_val: float = eval_math_at(expr_text, point_a + 1e-6)
            avg_lim: float = 0.5 * (left_val + right_val)
            clean_lim: str = (
                f"{int(round(avg_lim))}"
                if abs(avg_lim - round(avg_lim)) < 1e-5
                else f"{avg_lim:.6g}"
            )
            pretty_in: str = prettify_math_text(expr_text)
            steps: list[str] = [
                f"Concept: Checking what value f(x) = {pretty_in} approaches near x = {point_a}.",
                f"Left side ({point_a} − 0.000001) → {left_val:.6f} | "
                f"Right side ({point_a} + 0.000001) → {right_val:.6f}",
                f"Final Limit Value: {clean_lim}",
            ]
            return "\n".join(steps), clean_lim

        # Taylor Series Expansion around x = a up to degree n
        center_a: float = params[0] if len(params) >= 1 else 0.0
        degree_n: int = int(params[1]) if len(params) >= 2 else 2
        h_step: float = 1e-3
        f0: float = eval_math_at(expr_text, center_a)
        f1: float = (
            eval_math_at(expr_text, center_a + h_step)
            - eval_math_at(expr_text, center_a - h_step)
        ) / (2.0 * h_step)
        f2: float = (
            eval_math_at(expr_text, center_a + h_step)
            - 2.0 * f0
            + eval_math_at(expr_text, center_a - h_step)
        ) / (h_step ** 2)
        poly_str: str = prettify_math_text(
            f"{f0:.4g} + ({f1:.4g})*(x - {center_a}) + ({f2/2.0:.4g})*(x - {center_a})^2"
        )
        t_steps: list[str] = [
            f"Concept: Local polynomial approximation of {prettify_math_text(expr_text)} near x = {center_a} (degree {degree_n}).",
            f"Values at center: f({center_a}) = {f0:.4g}, slope f'({center_a}) = {f1:.4g}, curvature f''({center_a}) = {f2:.4g}",
            f"Polynomial Approximation: {poly_str}",
        ]
        return "\n".join(t_steps), poly_str
    except Exception as exc:
        return f"Expression Note: {exc}", "Invalid Expression"


# ==============================================================================
# ROUTES (16 ROUTES & 6 DISTINCT PAGES)
# ==============================================================================

@route
def index(state: State) -> Page:
    """Render the landing page introducing all workspaces on the site."""
    state.active_section = "Overview"
    return Page(
        state,
        [
            Header("PHYS227, Calculus & Engineering Science Platform"),
            Text(
                "Explore classic experimental physics labs, step-by-step calculus "
                "derivations, and real-world engineering course applications."
            ),
            LineBreak(),
            *build_navigation_bar(state),
            Header("Site Workspaces", 2),
            BulletedList(
                [
                    "Section 1 — Physics Labs & Manual: Classic experimental solvers "
                    "(Archimedes displacement, Atwood machine, suspended cables, "
                    "spring-launcher projectile, sled friction, bungee energy, magnetic "
                    "cart impulse, flywheel inertia, Foucault pendulum), labeled inputs, "
                    "and an in-person Lab Manual & Procedure viewer.",
                    "Section 2 — Calculus Solver & Tutor: Dropdown solver for "
                    "Derivatives, Partial Derivatives, Integrals, Double Integrals, "
                    "Limits, and Taylor Series with clean Unicode math formatting and "
                    "plain-language explanations.",
                    "Section 3 — Engineering Applications: Plain-English overviews and "
                    "key formulas showing how calculus powers Thermodynamics, Statics, "
                    "Fluid Mechanics, Kinetics & Dynamics, Mechanics of Materials, and "
                    "Heat Transfer.",
                    f"Total Logged Calculations in Current Session: {len(state.records)}",
                ]
            ),
        ],
    )


@route
def physics(state: State) -> Page:
    """Render Section 1: Classic Physics Experiments, UI Parameter Chooser & Manual."""
    state.active_section = "Physics Idea and Applications"
    active_info: dict[str, Any] = LAB_DETAILS.get(
        state.selected_lab, LAB_DETAILS[LAB_TOPICS[0]]
    )
    param_labels: list[str] = active_info["labels"]

    manual_info: dict[str, Any] = LAB_DETAILS.get(
        state.selected_manual_lab, LAB_DETAILS[LAB_TOPICS[0]]
    )

    quick_ref_rows: list[list[str]] = [
        ["Parameter Slot", "Active Experiment Variable", "Loaded Default"],
        ["Input 1", param_labels[0], state.p1_default],
        ["Input 2", param_labels[1], state.p2_default],
        ["Input 3", param_labels[2], state.p3_default],
        ["Input 4", param_labels[3], state.p4_default],
    ]

    guide_block: list[Any] = []
    if state.show_steps_or_guide:
        guide_block = [
            Table(quick_ref_rows),
            LineBreak(),
        ]

    return Page(
        state,
        [
            Header("Section 1: Physics Idea and Applications"),
            *build_navigation_bar(state),
            Header("A. Classic Physics Experiment Solver", 3),
            Text("Step 1 — Choose Experiment:"),
            SelectBox("selected_lab", LAB_TOPICS, state.selected_lab),
            Button("Load Lab Labels & Defaults", "/select_physics_lab"),
            LineBreak(),
            CheckBox("show_steps_or_guide", state.show_steps_or_guide),
            Text("Show Parameter Mapping Table"),
            LineBreak(),
            *guide_block,
            Text(f"Step 2 — Enter Measurements for [{state.selected_lab}]:"),
            LineBreak(),
            Text(param_labels[0]),
            TextBox("p1_str", state.p1_default),
            LineBreak(),
            Text(param_labels[1]),
            TextBox("p2_str", state.p2_default),
            LineBreak(),
            Text(param_labels[2]),
            TextBox("p3_str", state.p3_default),
            LineBreak(),
            Text(param_labels[3]),
            TextBox("p4_str", state.p4_default),
            LineBreak(),
            Button("Solve Experiment & Log Result", "/solve_physics"),
            LineBreak(),
            build_readonly_output_box(
                "Calculated Physics & Error Analysis Output (Read-Only)",
                state.latest_physics_output.split("\n"),
            ),
            HorizontalRule(),
            Header("B. In-Person Lab Manual: General Idea & Procedure", 3),
            Text("Select Any Experiment to View Its Theory & Step-by-Step Setup:"),
            SelectBox("selected_manual_lab", LAB_TOPICS, state.selected_manual_lab),
            Button("Load Experiment Idea & Procedure", "/load_lab_manual"),
            LineBreak(),
            build_readonly_output_box(
                f"Experiment Guide: {state.selected_manual_lab}",
                [
                    f"General Scientific Idea: {manual_info['general_idea']}",
                    "In-Person Experimental Procedure:",
                    *manual_info["procedure"],
                ],
            ),
            HorizontalRule(),
            Header("C. Repeated Trials & Discrepancy Error Analysis", 3),
            Text("Repeated Trial Values (comma- or space-separated):"),
            TextArea("trials_text", "5.02, 4.96, 5.05, 4.98, 5.01"),
            Text("Units:"),
            TextBox("units_str", "s"),
            Text("Cycle Divisor (1 for single events, 5 or 10 for beat intervals):"),
            TextBox("divisor_str", "1"),
            Button("Compute Trial Mean, Std Dev & PHYS227 Rounding", "/solve_trials"),
            HorizontalRule(),
            Header("D. Student Lab Notes Scratchpad (Editable)", 3),
            Text("Use this space for your own observations or lab report notes:"),
            LineBreak(),
            TextArea("notes_input", state.user_notes, rows=3, cols=85),
            LineBreak(),
            Button("Save Notes", "/save_notes"),
        ],
    )


@route
def select_physics_lab(
    state: State, selected_lab: str, show_steps_or_guide: bool
) -> Page:
    """Update active physics experiment, populate labeled defaults, and sync manual."""
    state.selected_lab = selected_lab
    state.selected_manual_lab = selected_lab
    state.show_steps_or_guide = show_steps_or_guide
    defaults: list[str] = LAB_DETAILS[selected_lab]["defaults"]
    state.p1_default = defaults[0]
    state.p2_default = defaults[1]
    state.p3_default = defaults[2]
    state.p4_default = defaults[3]
    return physics(state)


@route
def load_lab_manual(state: State, selected_manual_lab: str) -> Page:
    """Update the selected lab manual dropdown to display its idea and procedure."""
    state.selected_manual_lab = selected_manual_lab
    return physics(state)


@route
def solve_physics(
    state: State,
    selected_lab: str,
    show_steps_or_guide: bool,
    p1_str: str,
    p2_str: str,
    p3_str: str,
    p4_str: str,
) -> Page:
    """Process physics experiment inputs, update State fields, and log a WorkRecord."""
    state.selected_lab = selected_lab
    state.show_steps_or_guide = show_steps_or_guide
    state.p1_default = p1_str
    state.p2_default = p2_str
    state.p3_default = p3_str
    state.p4_default = p4_str

    p1: float = float(p1_str)
    p2: float = float(p2_str)
    p3: float = float(p3_str)
    p4: float = float(p4_str)

    summary, result_txt, status = solve_physics_formula(
        selected_lab, p1, p2, p3, p4
    )
    state.latest_physics_output = f"[{selected_lab}]\n{result_txt}"
    state.records.append(
        WorkRecord(
            section="Physics Idea and Applications",
            topic=selected_lab,
            inputs_summary=summary,
            final_yield=result_txt,
            status_note=status,
            raw_expr=f"{p1_str}, {p2_str}, {p3_str}, {p4_str}",
            raw_params=selected_lab,
        )
    )
    return physics(state)


@route
def solve_trials(
    state: State, trials_text: str, units_str: str, divisor_str: str
) -> Page:
    """Compute sample mean, sample std dev, and PHYS227 rounded uncertainty."""
    values: list[float] = parse_float_list(trials_text)
    divisor: int = max(1, int(divisor_str))
    mean_raw, std_raw = compute_sample_stats(values)
    per_val: float = mean_raw / divisor
    per_err: float = std_raw / divisor
    val_s, err_s = round_phys227(per_val, per_err)

    result_txt: str = (
        f"N={len(values)} | Mean={mean_raw:.5f}, StdDev={std_raw:.5f} | "
        f"Reported: ({val_s} ± {err_s}) {units_str}"
    )
    state.latest_physics_output = result_txt
    state.records.append(
        WorkRecord(
            section="Physics Idea and Applications",
            topic="Repeated Trials & Error Analysis",
            inputs_summary=f"N={len(values)}, divisor={divisor}",
            final_yield=result_txt,
            status_note="Rounded per Lab 1",
            raw_expr=trials_text,
            raw_params=f"{units_str}, {divisor_str}",
        )
    )
    return physics(state)


@route
def save_notes(state: State, notes_input: str) -> Page:
    """Persist user scratchpad notes in State and return to the active page."""
    state.user_notes = notes_input
    if state.active_section == "Calculus Calculations and Explanations":
        return calculus(state)
    if state.active_section == "Engineering & Science Applications Info":
        return applications(state)
    return physics(state)


@route
def calculus(state: State) -> Page:
    """Render Section 2: Calculus Calculations and Explanations."""
    state.active_section = "Calculus Calculations and Explanations"
    concept_explanation: str = CONCEPT_GUIDES.get(
        state.selected_tutor_topic,
        "Select a calculus concept below to read its plain-language intuition.",
    )
    return Page(
        state,
        [
            Header("Section 2: Calculus Calculations and Explanations"),
            *build_navigation_bar(state),
            Header("A. Step-by-Step Calculus Solver", 3),
            Text("1. Choose Calculation Type:"),
            SelectBox(
                "selected_calc_type",
                CALCULATION_TYPES,
                state.selected_calc_type,
            ),
            LineBreak(),
            Text("2. Enter Function f(x) or f(x, y) (examples: x^2 + 3*x, sin(x)/x, x + y):"),
            TextBox("expr_input", state.calc_expr_saved),
            LineBreak(),
            Text(
                "3. Enter Bounds / Variable / Order (comma-separated): "
                "[Derivative order: 1 or 2 | Partial var: x or y | "
                "Definite bounds: 0, 2 | Double bounds: 0, 1, 0, 2 | "
                "Limit point: 0 | Taylor center,degree: 0, 2]"
            ),
            TextBox("param_input", state.calc_param_saved),
            LineBreak(),
            CheckBox("show_steps_or_guide", state.show_steps_or_guide),
            Text("Show Plain-Language Concept & Intermediate Steps"),
            LineBreak(),
            Button("Calculate & Show Steps", "/solve_calculus"),
            Button("Clear Inputs", "/clear_calculus_inputs"),
            LineBreak(),
            build_readonly_output_box(
                "Step-by-Step Calculation & Final Yield (Read-Only)",
                state.latest_calculus_output.split("\n"),
            ),
            HorizontalRule(),
            Header("B. Calculus Concept & Theorem Explanations", 3),
            Text("Select Concept to Explain:"),
            SelectBox(
                "selected_tutor_topic",
                TUTOR_TOPICS,
                state.selected_tutor_topic,
            ),
            Button("Load Concept Explanation", "/explain_calculus"),
            LineBreak(),
            build_readonly_output_box(
                f"Conceptual Guide: {state.selected_tutor_topic}",
                [concept_explanation],
            ),
        ],
    )


@route
def clear_calculus_inputs(state: State) -> Page:
    """Reset the calculus expression and parameter boxes to blank."""
    state.calc_expr_saved = ""
    state.calc_param_saved = ""
    state.latest_calculus_output = "Inputs cleared. Enter a new function above."
    return calculus(state)


@route
def solve_calculus(
    state: State,
    selected_calc_type: str,
    expr_input: str,
    param_input: str,
    show_steps_or_guide: bool,
) -> Page:
    """Compute the requested calculus problem with steps, update State, and log."""
    state.selected_calc_type = selected_calc_type
    state.calc_expr_saved = expr_input
    state.calc_param_saved = param_input
    state.show_steps_or_guide = show_steps_or_guide

    steps_text, final_yield = solve_calculus_query(
        selected_calc_type, expr_input, param_input
    )

    pretty_expr: str = prettify_math_text(expr_input) if expr_input.strip() else "(blank)"
    if state.show_steps_or_guide:
        state.latest_calculus_output = (
            f"Mode: {selected_calc_type} | Function: {pretty_expr}\n"
            f"{steps_text}"
        )
    else:
        state.latest_calculus_output = (
            f"[{selected_calc_type}] f = {pretty_expr}  →  Final Yield: {final_yield}"
        )

    if expr_input.strip():
        state.records.append(
            WorkRecord(
                section="Calculus Calculations and Explanations",
                topic=selected_calc_type,
                inputs_summary=f"f = {pretty_expr} ({param_input or 'default'})",
                final_yield=final_yield,
                status_note="Solved",
                raw_expr=expr_input,
                raw_params=param_input,
            )
        )
    return calculus(state)


@route
def explain_calculus(state: State, selected_tutor_topic: str) -> Page:
    """Update the selected calculus explanation topic in State and re-render."""
    state.selected_tutor_topic = selected_tutor_topic
    return calculus(state)


@route
def applications(state: State) -> Page:
    """
    Render Section 3: Information page covering calculus applications,
    demonstrated scientific ideas, and engineering course overviews.
    """
    state.active_section = "Engineering & Science Applications Info"
    course_data: dict[str, Any] = COURSE_OVERVIEWS.get(
        state.selected_course, COURSE_OVERVIEWS["Thermodynamics"]
    )
    return Page(
        state,
        [
            Header("Section 3: Calculus Applications & Engineering Science Overview"),
            *build_navigation_bar(state),
            Header("A. How Calculus Demonstrates Core Scientific Ideas", 3),
            Text(
                "Every calculus operation models a fundamental physical principle—from "
                "instantaneous rates of change to spatial conservation laws:"
            ),
            LineBreak(),
            Table(CALCULUS_APPLICATIONS_ROWS),
            HorizontalRule(),
            Header("B. Engineering & Physics Course Calculation Quick-Guide", 3),
            Text("Choose an Engineering or Science Course:"),
            SelectBox(
                "selected_course",
                ENGINEERING_COURSES,
                state.selected_course,
            ),
            Button("Inspect Course Overview & Formulas", "/select_engineering_course"),
            LineBreak(),
            build_readonly_output_box(
                f"{state.selected_course} — Plain-Language Overview & Key Equations (Read-Only)",
                [
                    f"What This Course Is About: {course_data['plain_summary']}",
                    f"Scientific Idea Demonstrated: {course_data['scientific_idea']}",
                    f"How Calculus Is Used: {course_data['calculus_used']}",
                    "Key Engineering Formulas:",
                    *course_data["key_formulas"],
                ],
            ),
            HorizontalRule(),
            Header("C. Personal Study Notes (Editable)", 3),
            TextArea("notes_input", state.user_notes, rows=3, cols=85),
            LineBreak(),
            Button("Save Notes", "/save_notes"),
        ],
    )


@route
def select_engineering_course(state: State, selected_course: str) -> Page:
    """Update the selected engineering course in State and re-render info page."""
    state.selected_course = selected_course
    return applications(state)


@route
def log(state: State) -> Page:
    """Render the Combined Session Report Log iterating over all WorkRecords."""
    state.active_section = "Combined Report Log"
    table_rows: list[list[str]] = [
        ["#", "Section", "Topic / Mode", "Inputs", "Final Yield", "Status"]
    ]
    physics_count: int = 0
    calculus_count: int = 0

    for idx, rec in enumerate(state.records, start=1):
        if rec.section == "Physics Idea and Applications":
            physics_count += 1
        else:
            calculus_count += 1
        table_rows.append(
            [
                str(idx),
                rec.section,
                rec.topic,
                rec.inputs_summary,
                rec.final_yield,
                rec.status_note,
            ]
        )

    summary_text: str = (
        f"Combined Report Summary: {len(state.records)} total entries logged "
        f"({physics_count} in 'Physics Idea and Applications', "
        f"{calculus_count} in 'Calculus Calculations and Explanations')."
    )

    return Page(
        state,
        [
            Header("Combined Session Report Log"),
            *build_navigation_bar(state),
            Text(summary_text),
            LineBreak(),
            Table(table_rows),
            LineBreak(),
            Button("Restore Most Recent Input to Solver", "/restore_last_record"),
            Button("Undo Last Logged Entry", "/undo_last_log"),
            Button("Clear All Logged Records", "/clear_log"),
        ],
    )


@route
def restore_last_record(state: State) -> Page:
    """Jump back to the solver with the most recently logged record's inputs."""
    if not state.records:
        return log(state)
    last_rec: WorkRecord = state.records[-1]
    if last_rec.section == "Calculus Calculations and Explanations":
        state.selected_calc_type = last_rec.topic
        state.calc_expr_saved = last_rec.raw_expr
        state.calc_param_saved = last_rec.raw_params
        return calculus(state)

    if last_rec.topic in LAB_DETAILS:
        state.selected_lab = last_rec.topic
        parts: list[str] = [p.strip() for p in last_rec.raw_expr.split(",")]
        if len(parts) == 4:
            state.p1_default = parts[0]
            state.p2_default = parts[1]
            state.p3_default = parts[2]
            state.p4_default = parts[3]
    return physics(state)


@route
def undo_last_log(state: State) -> Page:
    """Remove only the most recent WorkRecord entry from State."""
    if state.records:
        removed: WorkRecord = state.records.pop()
        if removed.section == "Physics Idea and Applications":
            state.latest_physics_output = f"Undid entry: {removed.topic}"
        else:
            state.latest_calculus_output = f"Undid entry: {removed.topic}"
    return log(state)


@route
def clear_log(state: State) -> Page:
    """Clear all logged WorkRecord entries from State."""
    state.records = []
    state.latest_physics_output = "Log cleared. Ready for new physics calculations."
    state.latest_calculus_output = "Log cleared. Ready for new calculus problems."
    return log(state)


# ==============================================================================
# UNIT TESTS (Covering Helper Functions and All 16 Routes)
# ==============================================================================

def run_all_tests() -> None:
    """Execute comprehensive unit tests on all physics/calculus helpers and routes."""
    # Physics & statistics helper tests
    assert_equal(round_phys227(5.466, 0.252), ("5.5", "0.3"))
    assert_equal(evaluate_discrepancy(107.0, 2.0, 115.0, 3.0)[2], False)
    assert_equal(evaluate_discrepancy(9.78, 0.14, 9.81, 0.03)[2], True)
    mean_v, std_v = compute_sample_stats([5.2, 5.7, 5.5])
    assert_equal(round(mean_v, 3), 5.467)
    assert_equal(round(std_v, 3), 0.252)

    # Pretty math formatting test
    assert_equal(prettify_math_text("3*x^2 + 4*x"), "3·x² + 4·x")

    # Classic lab solver helper tests
    _, l1_res, l1_st = solve_physics_formula(
        "Lab 1: Archimedes Water Displacement Density", 134.5, 0.2, 50.0, 65.0
    )
    assert_equal("8.97" in l1_res, True)
    assert_equal(l1_st, "Matched Metal")

    _, l2_res, l2_st = solve_physics_formula(
        "Lab 2: Atwood Machine Gravity Acceleration", 0.200, 0.220, 1.000, 2.060
    )
    assert_equal("9.89" in l2_res, True)
    assert_equal(l2_st, "In Agreement")

    # Calculus helper tests (pure-Python engine)
    _, d_res = solve_calculus_query("Derivative (d/dx)", "x^3 + 2*x", "1")
    assert_equal(d_res, "3·x² + 2")
    _, pd_res = solve_calculus_query(
        "Partial Derivative (∂/∂x or ∂/∂y)", "x^2*y^3", "y"
    )
    assert_equal(pd_res, "3·x²·y²")
    _, indef_res = solve_calculus_query(
        "Indefinite Integral (∫ f(x) dx)", "3*x^2", ""
    )
    assert_equal(indef_res, "x³ + C")
    _, int_res = solve_calculus_query(
        "Definite Integral (∫_a^b f(x) dx)", "2*x", "0, 3"
    )
    assert_equal(int_res, "9")
    _, dbl_res = solve_calculus_query(
        "Double Integral (∬ f(x,y) dx dy)", "x + y", "0, 1, 0, 2"
    )
    assert_equal(dbl_res, "3")
    _, lim_res = solve_calculus_query(
        "Limit (lim_{x→a} f(x))", "sin(x)/x", "0"
    )
    assert_equal(lim_res, "1")

    # Route unit tests (all 16 routes)
    init_defs: list[str] = LAB_DETAILS[LAB_TOPICS[0]]["defaults"]
    test_state: State = State(
        active_section="Overview",
        selected_lab=LAB_TOPICS[0],
        selected_manual_lab=LAB_TOPICS[0],
        selected_calc_type=CALCULATION_TYPES[0],
        selected_tutor_topic=TUTOR_TOPICS[0],
        selected_course=ENGINEERING_COURSES[0],
        show_steps_or_guide=True,
        p1_default=init_defs[0],
        p2_default=init_defs[1],
        p3_default=init_defs[2],
        p4_default=init_defs[3],
        calc_expr_saved="",
        calc_param_saved="1",
        latest_physics_output="Ready.",
        latest_calculus_output="Ready.",
        user_notes="",
        records=[],
    )

    p_idx: Page = index(test_state)
    assert_equal(p_idx.state.active_section, "Overview")

    p_phys: Page = physics(test_state)
    assert_equal(p_phys.state.active_section, "Physics Idea and Applications")

    p_sel_lab: Page = select_physics_lab(
        test_state, "Lab 2: Atwood Machine Gravity Acceleration", True
    )
    assert_equal(
        p_sel_lab.state.selected_lab, "Lab 2: Atwood Machine Gravity Acceleration"
    )
    assert_equal(p_sel_lab.state.p1_default, "0.200")

    p_manual: Page = load_lab_manual(
        test_state, "Lab 9: Long-Wire Foucault Pendulum & Small Angle"
    )
    assert_equal(
        p_manual.state.selected_manual_lab,
        "Lab 9: Long-Wire Foucault Pendulum & Small Angle",
    )

    p_s_phys: Page = solve_physics(
        test_state,
        "Lab 2: Atwood Machine Gravity Acceleration",
        True,
        "0.200",
        "0.220",
        "1.000",
        "2.060",
    )
    assert_equal(len(p_s_phys.state.records), 1)

    p_trials: Page = solve_trials(test_state, "5.2, 5.7, 5.5", "cm", "1")
    assert_equal(len(p_trials.state.records), 2)

    p_notes: Page = save_notes(test_state, "Lab 2 time = 2.06 s")
    assert_equal(p_notes.state.user_notes, "Lab 2 time = 2.06 s")

    p_calc: Page = calculus(test_state)
    assert_equal(
        p_calc.state.active_section, "Calculus Calculations and Explanations"
    )

    p_s_calc: Page = solve_calculus(
        test_state,
        "Double Integral (∬ f(x,y) dx dy)",
        "x + y",
        "0, 1, 0, 2",
        True,
    )
    assert_equal(len(p_s_calc.state.records), 3)
    assert_equal(p_s_calc.state.records[2].final_yield, "3")
    assert_equal(p_s_calc.state.calc_expr_saved, "x + y")

    p_clr_in: Page = clear_calculus_inputs(test_state)
    assert_equal(p_clr_in.state.calc_expr_saved, "")

    p_exp: Page = explain_calculus(test_state, "Partial Derivatives")
    assert_equal(p_exp.state.selected_tutor_topic, "Partial Derivatives")

    p_app: Page = applications(test_state)
    assert_equal(
        p_app.state.active_section, "Engineering & Science Applications Info"
    )

    p_course: Page = select_engineering_course(test_state, "Fluid Mechanics")
    assert_equal(p_course.state.selected_course, "Fluid Mechanics")

    p_log: Page = log(test_state)
    assert_equal(p_log.state.active_section, "Combined Report Log")

    p_rest: Page = restore_last_record(test_state)
    assert_equal(p_rest.state.calc_expr_saved, "x + y")

    p_undo: Page = undo_last_log(test_state)
    assert_equal(len(p_undo.state.records), 2)

    p_clr: Page = clear_log(test_state)
    assert_equal(len(p_clr.state.records), 0)


# Run all unit tests on startup before starting the web server
run_all_tests()

if __name__ == "__main__":
    # Note: start_server launches the live web server and blocks execution,
    # so it cannot be unit tested directly.
    start_defaults: list[str] = LAB_DETAILS[LAB_TOPICS[0]]["defaults"]
    start_server(
        State(
            active_section="Overview",
            selected_lab=LAB_TOPICS[0],
            selected_manual_lab=LAB_TOPICS[0],
            selected_calc_type=CALCULATION_TYPES[0],
            selected_tutor_topic=TUTOR_TOPICS[0],
            selected_course=ENGINEERING_COURSES[0],
            show_steps_or_guide=True,
            p1_default=start_defaults[0],
            p2_default=start_defaults[1],
            p3_default=start_defaults[2],
            p4_default=start_defaults[3],
            calc_expr_saved="",
            calc_param_saved="1",
            latest_physics_output="Select an experiment above, enter parameters, and click Solve.",
            latest_calculus_output="Enter a function above and click Calculate.",
            user_notes="",
            records=[],
        )
    )
