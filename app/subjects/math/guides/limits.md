---
title: Limits
summary: What it means for a function to approach a value, one-sided limits, and continuity.
difficulty: core
---

## The idea

$\displaystyle\lim_{x \to a} f(x) = L$ means: we can make $f(x)$ as close to $L$ as we like by
taking $x$ close enough to $a$ (but not equal to $a$). The limit is about the *approach*, not
the value at $a$ itself.

## Why "not equal to a"

Consider $f(x) = \dfrac{x^2 - 1}{x - 1}$. At $x = 1$ this is $\frac{0}{0}$ — undefined. But for
every other $x$, $f(x) = x + 1$, so
$$\lim_{x\to 1}\frac{x^2-1}{x-1} = \lim_{x\to 1}(x+1) = 2.$$
The function has a hole at $x=1$, yet the limit exists. Limits let us talk about behaviour
*near* a point even where the function breaks down — exactly what derivatives need.

```desmos
{"type": "2d", "title": "(x^2 - 1)/(x - 1) approaches 2 at x = 1",
 "expressions": [{"latex": "y=\\frac{x^2-1}{x-1}"}, {"latex": "(1,2)"}]}
```

## One-sided limits and continuity

$\lim_{x\to a^-}$ approaches from the left, $\lim_{x\to a^+}$ from the right. The two-sided
limit exists only when both agree. A function is **continuous** at $a$ when
$$\lim_{x\to a} f(x) = f(a)$$
— no holes, jumps, or blow-ups. Continuity is the precise version of "you can draw it without
lifting your pen."

## Application

Limits define instantaneous speed (a derivative) and total accumulation (an integral). Every
idea in calculus rests on this single notion of approach.
