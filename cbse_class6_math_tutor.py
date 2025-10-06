# cbse_class6_math_tutor.py
# Streamlit app covering CBSE Grade 6 mathematics topics with hints & step-by-step solutions.
# Run: pip install streamlit
# Then: streamlit run cbse_class6_math_tutor.py

import random
from fractions import Fraction
import math
from typing import Dict, Any, Tuple, List, Callable, Optional

import streamlit as st

# =============================
# Personalization (edit these)
# =============================
STUDENT_NAME = "Ira" # Your daughter's name
SCHOOL_NAME = "CBSE Grade 6" # e.g., "GIIS Balewadi"

# ---------------------------------
# Utilities
# ---------------------------------

def difficulty_range(level: str) -> Tuple[int, int]:
    if level == "Easy":
        return (1, 20)
    if level == "Medium":
        return (10, 100)
    return (50, 300)  # Hard


def nearly_equal(a: float, b: float, tol: float = 1e-6) -> bool:
    return abs(a - b) <= tol


def fraction_to_mixed(fr: Fraction) -> str:
    if fr.denominator == 1:
        return str(fr.numerator)
    sign = -1 if fr < 0 else 1
    fr_abs = abs(fr)
    whole = fr_abs.numerator // fr_abs.denominator
    rem = fr_abs - whole
    if whole == 0:
        return f"{'-' if sign<0 else ''}{rem.numerator}/{rem.denominator}"
    if rem == 0:
        return f"{'-' if sign<0 else ''}{whole}"
    return f"{'-' if sign<0 else ''}{whole} {rem.numerator}/{rem.denominator}"


def parse_fraction(user_input: str) -> Optional[Fraction]:
    if user_input is None:
        return None
    s = user_input.strip()
    if not s:
        return None
    # Support forms: 3/4, 1 1/2, 1.25, -7
    try:
        if "/" in s:
            s2 = s.replace(" ", "")
            if s2.count("/") == 1 and s2.replace("/", "").lstrip("-").isdigit():
                num, den = s2.split("/")
                den = int(den)
                if den == 0:
                    return None
                return Fraction(int(num), den)
            # mixed like "1 1/2"
            if " " in s:
                parts = s.split()
                if len(parts) == 2 and "/" in parts[1] and parts[0].lstrip("-").isdigit():
                    whole = int(parts[0])
                    num, den = parts[1].split("/")
                    fr = Fraction(int(num), int(den))
                    fr = abs(fr)
                    if whole < 0:
                        return Fraction(whole) - fr
                    return Fraction(whole) + fr
        if "." in s:
            return Fraction(float(s)).limit_denominator()
        return Fraction(int(s), 1)
    except Exception:
        return None


def primes_upto(n: int) -> List[int]:
    if n < 2:
        return []
    sieve = [True] * (n+1)
    sieve[0] = sieve[1] = False
    for p in range(2, int(n**0.5)+1):
        if sieve[p]:
            step = p
            start = p*p
            sieve[start: n+1: step] = [False]*(((n - start)//step) + 1)
    return [i for i, ok in enumerate(sieve) if ok]


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for p in range(2, int(n**0.5) + 1):
        if n % p == 0:
            return False
    return True


def prime_factors(n: int) -> List[int]:
    factors = []
    d = 2
    nn = n
    while d*d <= nn:
        while nn % d == 0:
            factors.append(d)
            nn //= d
        d += 1
    if nn > 1:
        factors.append(nn)
    return factors


def gcd(a: int, b: int) -> int:
    return math.gcd(a, b)


def lcm(a: int, b: int) -> int:
    return abs(a*b) // math.gcd(a, b) if a and b else 0


def randint_exclude(lo: int, hi: int, exclude: int) -> int:
    while True:
        x = random.randint(lo, hi)
        if x != exclude:
            return x

# ---------------------------------
# Problem Generators per Syllabus
# Each returns: (question, correct_answer, hints[], steps[], answer_format)
# answer_format: "int"|"float"|"frac"|"text"
# ---------------------------------

# Chap 1: Numbers our Friends — place value, compare, round

def gen_numbers_our_friends(level: str):
    lo, hi = difficulty_range(level)
    a = random.randint(10**4, 10**6)
    mode = random.choice(["place_value", "compare", "round"])
    if mode == "place_value":
        s = str(a)
        pos = random.choice(range(len(s)))
        digit = int(s[pos])
        place = 10 ** (len(s) - pos - 1)
        q = f"Find the place value of digit {digit} in the number {a}."
        ans = digit * place
        hints = [
            "Write the number in expanded form.",
            "Place value = digit × (10 to the position)."
        ]
        steps = [
            f"{a} in expanded form shows {digit} at place {place}.",
            f"Place value = {digit} × {place} = {ans}."
        ]
        return q, ans, hints, steps, "int"
    if mode == "compare":
        b = randint_exclude(10**4, 10**6, a)
        q = f"Which is greater: {a} or {b}? Answer with the greater number."
        ans = max(a, b)
        hints = ["Compare the number of digits first, then compare from left digit to right."]
        steps = [
            f"Compare {a} and {b} digit by digit.",
            f"Greater number is {ans}."
        ]
        return q, ans, hints, steps, "int"
    # round to nearest thousand
    q = f"Round {a} to the nearest thousand."
    rem = a % 1000
    ans = a - rem + (1000 if rem >= 500 else 0)
    hints = ["Look at the hundreds digit to decide whether to round up or down."]
    steps = [
        f"Hundreds digit is {(rem//100)}; {'round up' if rem>=500 else 'round down' }.",
        f"Rounded value = {ans}."
    ]
    return q, ans, hints, steps, "int"

# Chap 2: Playing with numbers — factors, multiples, divisibility

def gen_playing_with_numbers(level: str):
    lo, hi = difficulty_range(level)
    mode = random.choice(["factors", "multiples", "divisibility"])
    n = random.randint(max(10, lo), max(50, hi))
    if mode == "factors":
        q = f"How many factors does {n} have?"
        cnt = 0
        for i in range(1, int(n**0.5)+1):
            if n % i == 0:
                cnt += 2 if i*i != n else 1
        ans = cnt
        hints = ["List factor pairs up to square root."]
        steps = [f"Counting factor pairs gives {ans} factors."]
        return q, ans, hints, steps, "int"
    if mode == "multiples":
        k = random.randint(2, 10)
        q = f"Find the {k}th multiple of {n}."
        ans = k * n
        hints = ["kth multiple = k × number."]
        steps = [f"{k} × {n} = {ans}."]
        return q, ans, hints, steps, "int"
    # divisibility by 2/3/5/9/10
    div = random.choice([2,3,5,9,10])
    q = f"Is {n} divisible by {div}? Answer Yes or No."
    if div == 2:
        ok = (n % 2 == 0)
    elif div == 3:
        ok = (sum(map(int, str(n))) % 3 == 0)
    elif div == 5:
        ok = (n % 5 == 0)
    elif div == 9:
        ok = (sum(map(int, str(n))) % 9 == 0)
    else:
        ok = (n % 10 == 0)
    ans = "Yes" if ok else "No"
    hints = ["Recall divisibility tests: last digit for 2,5,10; sum of digits for 3,9."]
    steps = [f"Apply the test → {ans}."]
    return q, ans, hints, steps, "text"

# Chap 3: More about numbers — prime/composite, prime factorization

def gen_more_about_numbers(level: str):
    lo, hi = difficulty_range(level)
    n = random.randint(max(10, lo), max(200, hi))
    mode = random.choice(["prime_composite", "prime_factorize"])
    if mode == "prime_composite":
        q = f"Is {n} prime or composite? (Answer 'Prime' or 'Composite')"
        ans = "Prime" if is_prime(n) else "Composite"
        hints = ["Try dividing by primes up to √n."]
        steps = [f"Testing factors up to √{n} shows it is {ans}."]
        return q, ans, hints, steps, "text"
    q = f"Write the prime factorization of {n} in ascending order separated by '×' (e.g., 2×2×3)."
    pf = prime_factors(n)
    ans = "×".join(map(str, pf))
    hints = ["Divide by the smallest possible prime repeatedly."]
    steps = [f"Prime factors: {pf} → {ans}."]
    return q, ans, hints, steps, "text"

# Chap 4: HCF and LCM

def gen_hcf_lcm(level: str):
    lo, hi = difficulty_range(level)
    a, b = random.randint(lo, hi), random.randint(lo, hi)
    mode = random.choice(["HCF", "LCM"])
    if mode == "HCF":
        g = gcd(a, b)
        q = f"Find HCF (GCD) of {a} and {b}."
        hints = ["Use Euclid's algorithm: gcd(a,b)=gcd(b,a mod b)."]
        steps = [f"gcd({a}, {b}) = {g}."]
        return q, g, hints, steps, "int"
    L = lcm(a, b)
    q = f"Find LCM of {a} and {b}."
    hints = ["LCM×HCF = product for two numbers."]
    steps = [f"lcm({a}, {b}) = {L}."]
    return q, L, hints, steps, "int"

# Chap 5: Whole numbers — successor, predecessor, number line ops

def gen_whole_numbers(level: str):
    lo, hi = difficulty_range(level)
    n = random.randint(lo, hi)
    mode = random.choice(["successor", "predecessor", "add"])
    if mode == "successor":
        q = f"Find the successor of {n}."
        return q, n+1, ["Successor means next whole number."], [f"{n} + 1 = {n+1}"], "int"
    if mode == "predecessor":
        q = f"Find the predecessor of {n}."
        return q, n-1, ["Predecessor means previous whole number."], [f"{n} - 1 = {n-1}"], "int"
    k = random.randint(lo, hi)
    q = f"Compute {n} + {k}."
    return q, n+k, ["Add on number line by moving right."], [f"{n}+{k}={n+k}"], "int"

# Chap 6: Integers — add/sub with negatives

def gen_integers(level: str):
    lo, hi = difficulty_range(level)
    a = random.randint(lo, hi) * random.choice([1, -1])
    b = random.randint(lo, hi) * random.choice([1, -1])
    op = random.choice(["+", "-"])
    if op == "+":
        ans = a + b
        q = f"Compute: {a} + {b}"
        hints = ["Adding a negative is like subtracting its absolute value."]
        steps = [f"{a} + {b} = {ans}"]
        return q, ans, hints, steps, "int"
    ans = a - b
    q = f"Compute: {a} - {b}"
    hints = ["Subtracting b means adding (−b)."]
    steps = [f"{a} - {b} = {a} + ({-b}) = {ans}"]
    return q, ans, hints, steps, "int"

# Chap 8: Fractions — add/sub/compare

def gen_fractions(level: str):
    lo, hi = difficulty_range(level)
    den1 = random.randint(2, 12)
    den2 = random.randint(2, 12)
    num1 = random.randint(1, den1 - 1)
    num2 = random.randint(1, den2 - 1)
    f1 = Fraction(num1, den1)
    f2 = Fraction(num2, den2)
    mode = random.choice(["add", "sub", "compare"])
    if mode == "compare":
        q = f"Which is greater: {num1}/{den1} or {num2}/{den2}? Answer as first/second/equal"
        left = f1 - f2
        ans = "first" if left > 0 else ("second" if left < 0 else "equal")
        hints = ["Use common denominator or cross multiplication."]
        steps = [f"Cross-multiply: {num1}×{den2} vs {num2}×{den1} → {ans}."]
        return q, ans, hints, steps, "text"
    L = (den1*den2)//math.gcd(den1, den2)
    s1 = f1.numerator * (L // f1.denominator)
    s2 = f2.numerator * (L // f2.denominator)
    if mode == "add":
        ans = Fraction(s1 + s2, L)
        q = f"Add: {num1}/{den1} + {num2}/{den2}"
        hints = ["Convert to like denominators using LCM; add numerators."]
        steps = [f"LCM={L}; equivalents {s1}/{L}, {s2}/{L}; sum={(s1+s2)}/{L} = {ans}"]
        return q, ans, hints, steps, "frac"
    ans = Fraction(s1 - s2, L)
    q = f"Subtract: {num1}/{den1} - {num2}/{den2}"
    hints = ["Use common denominator; subtract numerators."]
    steps = [f"LCM={L}; equivalents {s1}/{L}, {s2}/{L}; diff={(s1-s2)}/{L} = {ans}"]
    return q, ans, hints, steps, "frac"

# Chap 9: Decimals — place value, add/sub

def gen_decimals(level: str):
    lo, hi = difficulty_range(level)
    a = round(random.uniform(lo, hi), random.choice([1,2]))
    b = round(random.uniform(lo, hi), random.choice([1,2]))
    mode = random.choice(["add", "sub", "place"])
    if mode == "place":
        s = f"{a:.2f}"
        idx = random.choice([0,1])  # tenths/hundredths
        place = "tenths" if idx == 0 else "hundredths"
        digit = int(s.split(".")[1][idx])
        q = f"In {s}, what digit is at the {place} place?"
        hints = ["After decimal: tenths first, then hundredths."]
        steps = [f"Digits after decimal are {s.split('.')[1]}; {place} digit is {digit}."]
        return q, digit, hints, steps, "int"
    if mode == "add":
        q = f"Add the decimals: {a} + {b}"
        ans = round(a + b, 3)
        hints = ["Line up decimal points and add."]
        steps = [f"{a} + {b} = {ans}"]
        return q, ans, hints, steps, "float"
    q = f"Subtract the decimals: {a} - {b}"
    ans = round(a - b, 3)
    hints = ["Align decimal points and subtract."]
    steps = [f"{a} - {b} = {ans}"]
    return q, ans, hints, steps, "float"

# Chap 10: Introduction to algebra — evaluate simple expression

def gen_intro_algebra(level: str):
    lo, hi = difficulty_range(level)
    x = random.randint(1, 10)
    a, b = random.randint(1, 10), random.randint(0, 10)
    expr = random.choice([f"{a}*x+{b}", f"{a}*(x+{b})", f"{a}*x-{b}"])
    q = f"If x = {x}, evaluate {expr}."
    # safe eval
    ans = eval(expr, {"x": x})
    hints = ["Substitute x and follow order of operations (BODMAS)."]
    steps = [f"Substitute x={x} → {expr.replace('x', str(x))} = {ans}"]
    return q, ans, hints, steps, "int"

# Chap 11: Algebraic equations — solve ax + b = c

def gen_algebraic_equations(level: str):
    a = random.randint(1, 12)
    x = random.randint(1, 20)
    b = random.randint(0, 20)
    c = a*x + b
    q = f"Solve for x: {a}x + {b} = {c}"
    ans = x
    hints = ["Move b to RHS, then divide by a."]
    steps = [f"{a}x = {c} - {b} = {c-b}", f"x = {(c-b)}/{a} = {x}"]
    return q, ans, hints, steps, "int"

# Chap 12: Ratio and Proportion — simplify ratio, find missing in proportion

def gen_ratio_proportion(level: str):
    a, b = random.randint(2, 60), random.randint(2, 60)
    g = math.gcd(a, b)
    mode = random.choice(["simplify", "proportion"])
    if mode == "simplify":
        q = f"Simplify the ratio {a}:{b}. Write as a:b"
        ans = f"{a//g}:{b//g}"
        hints = ["Divide both terms by HCF."]
        steps = [f"HCF({a},{b})={g} → simplified {a//g}:{b//g}"]
        return q, ans, hints, steps, "text"
    # a:b = c:x → x = (b*c)/a
    c = random.randint(2, 60)
    x = (b*c)//a if (b*c) % a == 0 else round((b*c)/a, 2)
    q = f"If {a}:{b} = {c}:x, find x."
    ans = x
    hints = ["Use proportion equality: a/b = c/x → x = (b×c)/a."]
    steps = [f"x = ({b}×{c})/{a} = {x}"]
    return q, ans, hints, steps, "float" if isinstance(x, float) else "int"

# Chap 13: Basic geometrical ideas — perimeter triangle/simple angle naming (MCQ)

def gen_basic_geom(level: str):
    mode = random.choice(["perimeter_triangle", "angle_terms"])
    if mode == "perimeter_triangle":
        a, b, c = random.randint(3, 20), random.randint(3, 20), random.randint(3, 20)
        q = f"A triangle has sides {a} cm, {b} cm, {c} cm. Find its perimeter."
        ans = a + b + c
        hints = ["Perimeter = sum of side lengths."]
        steps = [f"{a}+{b}+{c} = {ans} cm"]
        return q, ans, hints, steps, "int"
    # Terms: point, line segment, ray, angle — MCQ style text
    term = random.choice(["point", "line segment", "ray", "angle"])
    definitions = {
        "point": "A precise location with no length or width.",
        "line segment": "A straight path between two endpoints.",
        "ray": "A line with one endpoint extending infinitely in one direction.",
        "angle": "Figure formed by two rays with a common endpoint."
    }
    q = f"Define: {term}."
    ans = definitions[term]
    hints = ["Recall geometry basics: point/segment/ray/angle."]
    steps = [ans]
    return q, ans, hints, steps, "text"

# Chap 14: Understanding elementary shapes — classify angle

def gen_elem_shapes(level: str):
    deg = random.randint(0, 180)
    q = f"Classify the angle {deg}° as acute/right/obtuse/straight."
    if deg == 90:
        ans = "right"
    elif deg == 180:
        ans = "straight"
    elif deg < 90:
        ans = "acute"
    elif deg > 90 and deg < 180:
        ans = "obtuse"
    else:
        ans = "acute"  # edge safety
    hints = ["acute<90°, right=90°, obtuse 90°–180°, straight=180°."]
    steps = [f"{deg}° fits category: {ans}."]
    return q, ans, hints, steps, "text"

# Chap 15: Three-Dimensional Shapes — faces/edges/vertices (MCQ)

def gen_3d_shapes(level: str):
    shape = random.choice(["cube", "cuboid", "cone", "cylinder", "sphere", "triangular prism"])
    props = {
        "cube": (6, 12, 8),
        "cuboid": (6, 12, 8),
        "cone": (1, 1, 1),  # curved surface counted as 1 face; 1 edge (rim), 1 vertex (apex)
        "cylinder": (3, 2, 0),  # 2 flat + 1 curved; 2 edges; 0 vertices
        "sphere": (1, 0, 0),
        "triangular prism": (5, 9, 6)
    }
    ask = random.choice(["faces", "edges", "vertices"])
    idx = {"faces": 0, "edges": 1, "vertices": 2}[ask]
    q = f"How many {ask} does a {shape} have?"
    ans = props[shape][idx]
    hints = ["Recall standard 3D shape properties."]
    steps = [f"{shape} → faces/edges/vertices = {props[shape]} → {ask} = {ans}"]
    return q, ans, hints, steps, "int"

# Chap 16: Constructions — simple concept check (perpendicular bisector steps)

def gen_constructions(level: str):
    mode = random.choice(["perp_bisector_steps", "angle_bisector_steps"])
    if mode == "perp_bisector_steps":
        q = "State the two main compass radii you use to construct a perpendicular bisector of a segment AB."
        ans = "Radius > half of AB, same radius from A and B."
        hints = ["Arcs from both endpoints with same radius greater than half the length."]
        steps = ["Open compass > half AB, draw arcs from A and B to intersect above/below; join intersections."]
        return q, ans, hints, steps, "text"
    q = "How do you start constructing the angle bisector of ∠ABC?"
    ans = "Draw an arc from B cutting BA and BC; then arcs from those points with equal radius."
    hints = ["Use the vertex as center to mark equal distances on both arms."]
    steps = ["Arc from B cuts BA, BC at P, Q; arcs from P and Q intersect; join with B."]
    return q, ans, hints, steps, "text"

# Chap 17: Symmetry — lines of symmetry count

def gen_symmetry(level: str):
    shape = random.choice(["equilateral triangle", "square", "rectangle", "circle", "isosceles triangle"])
    lines = {
        "equilateral triangle": 3,
        "square": 4,
        "rectangle": 2,
        "circle": float("inf"),
        "isosceles triangle": 1
    }
    q = f"How many lines of symmetry does a {shape} have? (Use 'infinite' for circle)"
    ans = "infinite" if math.isinf(lines[shape]) else lines[shape]
    hints = ["Recall standard symmetry counts for common shapes."]
    steps = [f"{shape} has {ans} line(s) of symmetry."]
    return q, ans, hints, steps, "text" if isinstance(ans, str) else "int"

# Chap 18: Perimeter and area — rectangle/square/triangle

def gen_perimeter_area(level: str):
    mode = random.choice(["rect_area", "rect_perim", "square_area", "tri_area"])
    if mode == "rect_area":
        l, w = random.randint(2, 30), random.randint(2, 30)
        q = f"Rectangle length {l} cm, width {w} cm. Find area (cm²)."
        ans = l * w
        hints = ["Area = l×w."]
        steps = [f"{l}×{w} = {ans} cm²"]
        return q, ans, hints, steps, "int"
    if mode == "rect_perim":
        l, w = random.randint(2, 30), random.randint(2, 30)
        q = f"Rectangle length {l} cm, width {w} cm. Find perimeter (cm)."
        ans = 2 * (l + w)
        hints = ["Perimeter = 2(l+w)."]
        steps = [f"2({l}+{w}) = {2*(l+w)} cm → {ans} cm"]
        return q, ans, hints, steps, "int"
    if mode == "square_area":
        s = random.randint(2, 40)
        q = f"Square side {s} cm. Find area (cm²)."
        ans = s*s
        hints = ["Area = side²."]
        steps = [f"{s}×{s} = {ans} cm²"]
        return q, ans, hints, steps, "int"
    b, h = random.randint(2, 40), random.randint(2, 40)
    q = f"Triangle base {b} cm, height {h} cm. Find area (cm²)."
    ans = 0.5 * b * h
    hints = ["Area = 1/2 × base × height."]
    steps = [f"0.5×{b}×{h} = {ans} cm²"]
    return q, ans, hints, steps, "float"

# Chap 19: Data handling — mean/median/mode of small list

def gen_data_handling(level: str):
    n = random.randint(5, 7)
    arr = [random.randint(1, 30) for _ in range(n)]
    mode = random.choice(["mean", "median", "mode"])
    if mode == "mean":
        q = f"Find the mean of the data: {arr} (give as decimal if needed)."
        ans = round(sum(arr)/len(arr), 2)
        hints = ["Mean = (sum of data)/(number of values)."]
        steps = [f"sum={sum(arr)}, count={len(arr)}, mean={ans}"]
        return q, ans, hints, steps, "float"
    if mode == "median":
        q = f"Find the median of the data: {arr}"
        srt = sorted(arr)
        m = srt[len(arr)//2] if len(arr)%2==1 else (srt[len(arr)//2-1]+srt[len(arr)//2])/2
        ans = m if isinstance(m, int) else round(m, 2)
        hints = ["Order data, choose middle (or average middle two)."]
        steps = [f"sorted={srt}; median={ans}"]
        return q, ans, hints, steps, "float" if isinstance(ans, float) else "int"
    q = f"Find the mode of the data: {arr} (if tie, give any one highest-frequency value)"
    freq: Dict[int,int] = {}
    for v in arr:
        freq[v] = freq.get(v,0)+1
    maxf = max(freq.values())
    candidates = [k for k,v in freq.items() if v==maxf]
    ans = random.choice(candidates)
    hints = ["Mode = value with highest frequency."]
    steps = [f"frequencies={freq}; mode could be {candidates} → {ans}"]
    return q, ans, hints, steps, "int"

# Chap 7: Mathematical Pattern — number patterns

def gen_math_pattern(level: str):
    # Arithmetic sequence missing term
    a1 = random.randint(1, 20)
    d = random.randint(1, 10)
    n = random.randint(5, 8)
    seq = [a1 + i*d for i in range(n)]
    idx = random.randint(1, n-2)
    missing = seq[idx]
    shown = seq.copy()
    shown[idx] = "__"
    q = f"Fill the missing term in the pattern: {shown}"
    ans = missing
    hints = ["Look for constant difference between consecutive terms."]
    steps = [f"Common difference d={d}; missing term is previous+{d} or next-{d} → {missing}"]
    return q, ans, hints, steps, "int"

# Topic registry (aligned to school's yearly plan)
TOPICS: Dict[str, Callable[[str], Tuple[str, Any, List[str], List[str], str]]] = {
    "Chap 1: Numbers our Friends": gen_numbers_our_friends,
    "Chap 2: Playing with Numbers": gen_playing_with_numbers,
    "Chap 3: More About Numbers": gen_more_about_numbers,
    "Chap 4: HCF & LCM": gen_hcf_lcm,
    "Chap 5: Whole Numbers": gen_whole_numbers,
    "Chap 6: Integers": gen_integers,
    "Chap 8: Fractions": gen_fractions,
    "Chap 9: Decimals": gen_decimals,
    "Chap 10: Introduction to Algebra": gen_intro_algebra,
    "Chap 11: Algebraic Equations": gen_algebraic_equations,
    "Chap 12: Ratio & Proportion": gen_ratio_proportion,
    "Chap 13: Basic Geometrical Ideas": gen_basic_geom,
    "Chap 14: Understanding Elementary Shapes": gen_elem_shapes,
    "Chap 15: Three-Dimensional Shapes": gen_3d_shapes,
    "Chap 16: Constructions": gen_constructions,
    "Chap 17: Symmetry": gen_symmetry,
    "Chap 18: Perimeter & Area": gen_perimeter_area,
    "Chap 19: Data Handling": gen_data_handling,
    "Chap 7: Mathematical Pattern": gen_math_pattern,
}

# ---------------------------------
# Streamlit UI
# ---------------------------------

st.set_page_config(page_title="CBSE Class 6 Math Tutor", page_icon="🧮", layout="wide")
st.title("🧮 CBSE Class 6 Math Tutor — Full Syllabus")
st.caption("Aligned with Grade 6 topics: numbers, factors, HCF/LCM, fractions & decimals, algebra, geometry, mensuration, data handling, and patterns.")

with st.sidebar:
    st.header("Practice Settings")
    topic = st.selectbox("Topic", list(TOPICS.keys()))
    difficulty = st.select_slider("Difficulty", options=["Easy", "Medium", "Hard"], value="Easy")
    st.markdown("---")
    st.caption("Click **New Problem** for fresh questions. Use hints before revealing steps.")

if "problem" not in st.session_state:
    st.session_state.problem = None
if "hints_shown" not in st.session_state:
    st.session_state.hints_shown = 0
if "revealed" not in st.session_state:
    st.session_state.revealed = False
if "last_topic" not in st.session_state:
    st.session_state.last_topic = topic
if "last_difficulty" not in st.session_state:
    st.session_state.last_difficulty = difficulty


def new_problem():
    gen = TOPICS[topic]
    q, ans, hints, steps, fmt = gen(difficulty)
    st.session_state.problem = {
        "question": q,
        "answer": ans,
        "hints": hints,
        "steps": steps,
        "fmt": fmt,
        "topic": topic,
        "difficulty": difficulty,
    }
    st.session_state.hints_shown = 0
    st.session_state.revealed = False
    st.session_state.last_topic = topic
    st.session_state.last_difficulty = difficulty


cols = st.columns([1,1,1,1])
if cols[0].button("🎲 New Problem", use_container_width=True):
    new_problem()
if cols[1].button("💾 Save This Q&A", use_container_width=True):
    prob = st.session_state.get("problem")
    if prob:
        st.session_state.setdefault("history", []).append(prob)
        st.success("Saved to in-session history (clears on app restart).")
if cols[2].button("📋 Show History", use_container_width=True):
    hist = st.session_state.get("history", [])
    if not hist:
        st.info("No saved items yet.")
    else:
        for i, p in enumerate(hist, 1):
            with st.expander(f"Saved #{i}: {p['topic']} [{p['difficulty']}]"):
                st.markdown(f"**Q:** {p['question']}")
                st.markdown("**A:** " + (fraction_to_mixed(p['answer']) if isinstance(p['answer'], Fraction) else str(p['answer'])))
                st.markdown("**Steps:**")
                for j, s in enumerate(p['steps'], 1):
                    st.write(f"{j}. {s}")
if cols[3].button("🧹 Clear History", use_container_width=True):
    st.session_state["history"] = []
    st.success("History cleared.")

# Generate first problem on load or when topic/difficulty changes
if st.session_state.problem is None or \
   st.session_state.last_topic != topic or \
   st.session_state.last_difficulty != difficulty:
    new_problem()

prob = st.session_state.problem

st.subheader("Question")
st.write(prob["question"])

# Answer input
st.markdown("### Your Answer")
ans_in = st.text_input("Enter your answer (e.g., 15, -7, 3/4, 1 1/2, 12.5, 'Prime', 'right').", key="ans_input")

# Buttons
check_col, hint_col, reveal_col = st.columns([1,1,1])
feedback = st.empty()


def normalized_correct_answer(ans, fmt):
    if isinstance(ans, Fraction):
        return float(ans)
    if fmt in ("int", "float") and isinstance(ans, (int, float)):
        return float(ans)
    return ans

if check_col.button("✅ Check"):
    fmt = prob["fmt"]
    correct = normalized_correct_answer(prob["answer"], fmt)
    user_val = None
    ok = False
    if fmt in ("int", "float", "frac"):
        # Try fraction first
        fr = parse_fraction(ans_in)
        if fr is not None:
            user_val = float(fr)
            ok = nearly_equal(user_val, float(correct), 1e-6)
        else:
            try:
                user_val = float(ans_in)
                ok = nearly_equal(user_val, float(correct), 1e-6)
            except Exception:
                ok = False
    else:
        # text compare (case-insensitive, strip)
        if isinstance(correct, str):
            ok = ans_in.strip().lower() == correct.strip().lower()
        else:
            ok = False
    if ok:
        feedback.success("Great job! ✅ Your answer is correct.")
    else:
        feedback.error("Not quite. ❌ Try a hint or reveal the steps to learn.")

if hint_col.button("💡 Show Hint"):
    if st.session_state.hints_shown < len(prob["hints"]):
        st.session_state.hints_shown += 1

if reveal_col.button("👀 Reveal Steps & Answer"):
    st.session_state.revealed = True

# Show hints
if st.session_state.hints_shown > 0:
    st.markdown("### Hints")
    for i in range(st.session_state.hints_shown):
        st.write(f"**Hint {i+1}:** {prob['hints'][i]}")

# Show steps and final answer
if st.session_state.revealed:
    st.markdown("### Step-by-Step Solution")
    for i, step in enumerate(prob["steps"], start=1):
        st.write(f"**Step {i}:** {step}")

    st.markdown("### Final Answer")
    if isinstance(prob["answer"], Fraction):
        st.write(f"{prob['answer']}  (mixed: {fraction_to_mixed(prob['answer'])})")
    else:
        st.write(f"{prob['answer']}")

st.markdown("---")
st.caption(
    "This app is a learning aid. Encourage reasoning with hints before checking answers. "
    "Extend with worksheets, progress charts, and more geometry visuals as next steps."
)

