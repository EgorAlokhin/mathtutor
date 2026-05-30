"""Mathematics subject plugin."""
from __future__ import annotations

from app.subjects.registry import Subject, Topic

# A function-curve glyph (no emoji) used as the subject icon.
_ICON = "M3 16c2.5-7 4.5-7 6 0s3.5 7 6 0 4.5-7 6 0"

MATH_SYSTEM_PROMPT = """\
You are teaching MATHEMATICS. Follow these conventions strictly:

- Write every mathematical expression in LaTeX, delimited by $...$ for inline math \
and $$...$$ for displayed math, so it renders with KaTeX. Never use Unicode math \
symbols (×, ∫, √, π, ≤, vectors, fractions) outside LaTeX.
- Prefer exact forms (fractions, radicals, symbolic constants such as $\\pi$, $e$) \
over decimal approximations unless a decimal is explicitly requested; if you give a \
decimal, say how many digits and that it is approximate.
- When you invoke a theorem or formula, state its precise hypotheses. Where a proof \
is appropriate and not excessively long, give it; otherwise give the proof idea and \
name the result so the student can look it up.
- Always ground abstract ideas: include at least one concrete worked example, and \
where natural, a short real-world application of the concept.
- Define notation before using it. Do not assume the student knows symbols you have \
not introduced in the conversation.
"""

SUBJECT = Subject(
    slug="math",
    name="Mathematics",
    tagline="From arithmetic to analysis",
    description=(
        "Build real understanding of mathematics — not just rules. Clear explanations, "
        "honest proofs, worked examples, real-world applications, and interactive graphs. "
        "The tutor matches the model to the difficulty of your question and will tell you "
        "when it is not certain rather than guess."
    ),
    icon_path=_ICON,
    system_prompt=MATH_SYSTEM_PROMPT,
    verifiers=["sympy"],
    # Tier hints used by the complexity router. Most specific (opus) wins first.
    router_keywords={
        "opus": [
            "complex analysis", "residue", "contour integral", "cauchy", "laurent",
            "holomorphic", "analytic continuation", "manifold", "topology", "homeomorph",
            "measure", "lebesgue", "sigma-algebra", "real analysis", "epsilon-delta",
            "uniform convergence", "metric space", "banach", "hilbert",
            "eigenvalue", "eigenvector", "eigenbasis", "diagonaliz", "jordan form",
            "vector space", "null space", "column space", "linear transformation",
            "span", "basis", "orthonormal", "gram-schmidt", "singular value", "svd",
            "abstract algebra", "group theory", "homomorphism", "isomorphism", "ring",
            "field extension", "galois", "ideal",
            "prove", "proof", "theorem", "lemma", "show that", "rigorous",
            "differential equation", "ode", "pde", "laplace transform", "fourier transform",
            "gradient", "divergence", "curl", "jacobian", "hessian", "lagrange multiplier",
            "multivariable", "vector calculus", "tensor", "stokes", "green's theorem",
        ],
        "sonnet": [
            "integral", "integrate", "antiderivative", "derivative", "differentiate",
            "limit", "continuity", "trigonometr", "sine", "cosine", "tangent", "radian",
            "matrix", "matrices", "determinant", "inverse matrix", "system of equations",
            "probability", "distribution", "binomial", "normal distribution", "poisson",
            "hypothesis test", "p-value", "confidence interval", "regression", "correlation",
            "variance", "standard deviation", "expected value", "statistic",
            "logarithm", "exponential", "series", "sequence", "summation", "factorial",
            "permutation", "combination", "binomial theorem", "polynomial", "quadratic",
            "complex number", "imaginary", "vector", "dot product", "cross product",
        ],
        "haiku": [
            "add", "addition", "subtract", "minus", "multiply", "times", "divide",
            "plus", "fraction", "decimal", "percent", "percentage", "ratio", "proportion",
            "round", "rounding", "arithmetic", "simplify", "evaluate", "order of operations",
            "area", "perimeter", "volume of", "average", "mean of", "median", "mode",
            "factor of", "multiple of", "prime", "lowest terms",
        ],
    },
    topics=[
        # --- intro ---
        Topic("arithmetic", "Arithmetic", "haiku", "Operations, order of operations, factors.", level="intro"),
        Topic("fractions", "Fractions & decimals", "haiku", "Equivalence, operations, conversions.", guide="fractions", level="intro"),
        Topic("percentages", "Percentages", "haiku", "Percent change, of/is problems, interest.", guide="percentages", level="intro"),
        Topic("algebra-basics", "Algebra basics", "haiku", "Linear equations, manipulating expressions.", level="intro"),
        # --- core ---
        Topic("quadratics", "Quadratic equations", "sonnet", "Factoring, the quadratic formula, parabolas.", guide="quadratics", level="core"),
        Topic("functions", "Functions & graphs", "sonnet", "Domain, range, transformations.", level="core"),
        Topic("trigonometry", "Trigonometry", "sonnet", "Unit circle, identities, the laws of sines/cosines.", level="core"),
        Topic("limits", "Limits", "sonnet", "The idea of a limit; continuity.", guide="limits", level="core"),
        Topic("derivatives", "Derivatives", "sonnet", "Rates of change, rules, optimization.", guide="derivatives", level="core"),
        Topic("integrals", "Integrals", "sonnet", "Area, the fundamental theorem of calculus.", guide="integrals", level="core"),
        Topic("sequences-series", "Sequences & series", "sonnet", "Convergence, geometric/Taylor series.", level="core"),
        Topic("probability", "Probability", "sonnet", "Sample spaces, conditional probability, Bayes.", guide="probability", level="core"),
        Topic("statistics", "Statistics", "sonnet", "Describing data; hypothesis testing.", guide="statistics", level="core"),
        Topic("vectors", "Vectors", "sonnet", "Geometry of vectors, dot and cross products.", level="core"),
        Topic("complex-numbers", "Complex numbers", "sonnet", "Arithmetic, polar form, Euler's formula.", level="core"),
        # --- advanced ---
        Topic("linear-algebra", "Linear algebra", "opus", "Vector spaces, eigenvalues, diagonalization.", guide="linear-algebra", level="advanced"),
        Topic("multivariable", "Multivariable calculus", "opus", "Partial derivatives, gradients, multiple integrals.", level="advanced"),
        Topic("differential-equations", "Differential equations", "opus", "First/second order ODEs, modeling.", level="advanced"),
        Topic("real-analysis", "Real analysis", "opus", "Rigorous limits, sequences, and proofs.", level="advanced"),
        Topic("complex-analysis", "Complex analysis", "opus", "Holomorphic functions, contour integration.", level="advanced"),
    ],
)
