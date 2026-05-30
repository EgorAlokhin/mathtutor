---
title: Quadratic equations
summary: Solving ax² + bx + c = 0 by factoring, completing the square, and the quadratic formula — and where the formula comes from.
difficulty: core
---

## What a quadratic is

A **quadratic equation** has the form

$$ax^2 + bx + c = 0, \qquad a \neq 0.$$

Its graph $y = ax^2 + bx + c$ is a **parabola**. The solutions (or *roots*) are the
$x$-values where the parabola crosses the $x$-axis.

```desmos
{"type": "2d", "title": "y = x^2 - x - 2, roots at x = -1 and x = 2",
 "expressions": [{"latex": "y=x^2-x-2"}, {"latex": "(-1,0)"}, {"latex": "(2,0)"}]}
```

## Three ways to solve

### 1. Factoring
If you can write $ax^2+bx+c = a(x-r)(x-s)$, then the roots are $r$ and $s$. Example:
$x^2 - x - 2 = (x-2)(x+1)$, so $x = 2$ or $x = -1$.

### 2. Completing the square
Rewrite so one side is a perfect square. This is also where the general formula comes from.

### 3. The quadratic formula
Always works:

$$x = \frac{-b \pm \sqrt{b^2 - 4ac}}{2a}.$$

## Where the formula comes from (derivation)

Start from $ax^2 + bx + c = 0$, divide by $a$, and complete the square:

$$x^2 + \tfrac{b}{a}x = -\tfrac{c}{a}
\;\Longrightarrow\;
\left(x + \tfrac{b}{2a}\right)^2 = \frac{b^2 - 4ac}{4a^2}.$$

Taking square roots and solving for $x$ gives the formula. The quantity under the root,
$\Delta = b^2 - 4ac$, is the **discriminant**:

- $\Delta > 0$: two real roots,
- $\Delta = 0$: one repeated root (the vertex touches the axis),
- $\Delta < 0$: two complex-conjugate roots (the parabola misses the axis).

## Application

Projectile height is quadratic in time: $h(t) = h_0 + v_0 t - \tfrac{1}{2} g t^2$. Setting
$h(t) = 0$ and solving tells you *when* the projectile lands — a direct use of the formula.
